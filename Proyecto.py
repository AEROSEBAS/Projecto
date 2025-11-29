from bs4 import BeautifulSoup
from urllib.parse import urljoin 
import time
import re 
import requests
# --- CONFIGURACIÓN GLOBAL ---
BASE_URL = "https://www.cinemark-peru.com" 
URL_INICIO = BASE_URL + "/peliculas"

HEADERS = {
    # Usar un User-Agent simula un navegador real, lo cual es buena práctica.
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# --- FUNCIÓN 1: RASTREAR Y EXTRAER LA LISTA DE PELÍCULAS ---
def crawl_movie_list(start_url):
    """
    Rastrea la página principal, extrayendo el título, el enlace de detalle
    y la URL del póster de cada película.
    """
    movies_to_process = []
    
    print(f"🌐 Conectando a la cartelera principal: {start_url}...")
    
    try:
        response = requests.get(start_url, headers=HEADERS)
        response.raise_for_status() # Lanza un error para códigos de estado 4xx/5xx
        soup = BeautifulSoup(response.text, 'html.parser')
        print("✅ Conexión exitosa. Buscando enlaces y pósters...")

        # Buscamos el elemento <a> que contiene data-testid='movie-link'
        movie_links = soup.find_all('a', {'data-testid': 'movie-link'})
        
        if not movie_links:
            print("❌ No se encontraron enlaces de películas. Verifique los selectores.")
            return movies_to_process

        for link_tag in movie_links:
            # 1. Extraer el Enlace (href)
            relative_url = link_tag['href']
            full_movie_url = urljoin(BASE_URL, relative_url)
            
            # 2. Extraer el Título (etiqueta <h3> con data-testid='movie-title')
            title_tag = link_tag.find('h3', {'data-testid': 'movie-title'})
            titulo = title_tag.text.strip() if title_tag else "Título no encontrado"
            
            # 3. Extraer la URL de la Imagen (Póster)
            # Buscamos la etiqueta <img> dentro de la etiqueta <a>
            image_tag = link_tag.find('img')
            
            poster_url = image_tag['src'] if image_tag and 'src' in image_tag.attrs else "URL de póster no encontrada"
            
            movies_to_process.append({
                "Titulo": titulo,
                "URL_Detalle": full_movie_url,
                "URL_Poster": poster_url
            })

    except requests.exceptions.HTTPError as e:
        print(f"\n❌ Error HTTP al acceder a la lista principal: {e}")
    except Exception as e:
        print(f"\n❌ Ocurrió un error inesperado al rastrear la cartelera: {e}")
        
    return movies_to_process

# --- FUNCIÓN 2: EXTRAER CINES Y FORMATOS PARA UNA PELÍCULA ESPECÍFICA (CORREGIDA) ---
def extract_cinema_options(movie_detail_url):
    """
    Va a la URL de detalle de la película y extrae la lista de cines y formatos.
    """
    print(f"🔄 Buscando cines en la página de detalle: {movie_detail_url}")
    time.sleep(1) # Pausa por buena práctica

    try:
        response = requests.get(movie_detail_url, headers=HEADERS)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        cinema_list = []
        
        # 1. ENCONTRAR EL NOMBRE DEL CINE (h4) Y OBTENER SU CONTENEDOR PADRE
        
        # Buscamos todos los h4 que actúan como encabezados de cine.
        # En el HTML proporcionado, el nombre del cine es un h4 que a su vez está dentro 
        # de un div que es el contenedor del cine.
        
        # Primero, encontramos todos los elementos 'h4' que contienen nombres de cines.
        name_tags = soup.find_all('h4')
        
        # Filtramos los h4 para asegurar que sean nombres de cine (generalmente son los que tienen mayúsculas)
        potential_cinema_names = [tag for tag in name_tags if tag.text.strip().isupper() and len(tag.text.strip()) > 5]
        
        cinema_containers = []
        for name_tag in potential_cinema_names:
            # Subimos dos niveles para encontrar el contenedor principal del cine.
            # (h4 -> div -> div). Esto es un patrón de anidamiento típico en MUI.
            try:
                # El contenedor principal del cine es el abuelo del <h4>
                container = name_tag.parent.parent
                if container:
                    cinema_containers.append(container)
            except AttributeError:
                continue

        if not cinema_containers:
            # Si el método de h4.parent.parent falla, intentamos el rol tabpanel otra vez.
            cinema_containers = soup.find_all('div', {'role': 'tabpanel'})
            
        if not cinema_containers:
            return {"Error": "No se encontraron contenedores de cine (Intento de h4.parent.parent fallido). La estructura es demasiado dinámica o no se pudo aislar el contenedor."}
        
        # 2. CONTINUAR CON EL BUCLE DE EXTRACCIÓN
        # La lógica para extraer el nombre y el formato DENTRO del bucle DEBE MANTENERSE 
        # como la última corrección, ya que es más flexible.
        
        for container in cinema_containers:
            # A. Extraer Nombre del Cine (ya lo tenemos, o lo buscamos en el h4)
            name_tag = container.find('h4')
            cinema_name = name_tag.text.strip() if name_tag else "Nombre Desconocido"

            # B. Extraer Formatos (se mantiene la lógica robusta de buscar formatos en los showtime_boxes)
            formats_set = set()
            showtime_boxes = container.find_all('div', class_=lambda x: x and 'show-time-box' in x)
            
            for box in showtime_boxes:
                # ... (resto de la lógica de formatos)
                format_tag = box.find('p', class_=lambda x: x and 'MuiTypography-body2' in x)
                
                if format_tag:
                    text_content = format_tag.text.strip()
                    if 'REAL 3D' in text_content: formats_set.add('REAL 3D')
                    elif 'D-BOX' in text_content: formats_set.add('D-BOX')
                    elif 'SALA XD' in text_content: formats_set.add('SALA XD')
                    elif '2D' in text_content: formats_set.add('2D')
                    elif '3D' in text_content: formats_set.add('3D')

            cinema_formats = " · ".join(sorted(list(formats_set))) 
            
            if cinema_name != "Nombre Desconocido" and formats_set:
                cinema_list.append({
                    "Nombre_Cine": cinema_name,
                    "Formatos": cinema_formats if cinema_formats else "Formatos no especificados"
                })

        return cinema_list

    except requests.exceptions.RequestException as e:
        return {"Error": f"Fallo al acceder a la URL: {e}"}
    except Exception as e:
        return {"Error": f"Error al parsear el HTML: {e}"}
        
# --- FUNCIÓN PRINCIPAL DE SIMULACIÓN Y PRUEBA (MODIFICADA) ---
def simulate_movie_selection_and_cinema_fetch():
    """Simula el flujo de trabajo: obtiene cartelera, permite al usuario elegir una película y busca cines."""
    
    # PASO 1: OBTENER LA CARTELERA GENERAL
    all_movies = crawl_movie_list(URL_INICIO)
    
    if not all_movies:
        print("\nEl rastreo de la cartelera falló o no encontró películas. Terminando.")
        return

    print("\n" + "="*70)
    print(f"🎬 Paso 1: Cartelera Encontrada ({len(all_movies)} películas). Elige una opción: 🎬")
    print("="*70)

    # 1. Mostrar la lista numerada
    for i, movie in enumerate(all_movies):
        # El número de opción es (índice + 1)
        print(f"[{i + 1}] - {movie['Titulo']}")
    
    # 2. Solicitar la elección al usuario
    while True:
        try:
            choice = input("\n➡️ Ingresa el número de la película que deseas ver (o 'q' para salir): ")
            
            if choice.lower() == 'q':
                print("Saliendo del programa.")
                return

            choice_index = int(choice) - 1 # Convertir a índice basado en 0
            
            if 0 <= choice_index < len(all_movies):
                movie_to_check = all_movies[choice_index]
                break
            else:
                print(f"❌ Número inválido. Por favor, ingresa un número entre 1 y {len(all_movies)}.")
        except ValueError:
            print("❌ Entrada inválida. Por favor, ingresa un número entero.")
        except Exception as e:
            print(f"Ocurrió un error: {e}")
            return
    
    # Se ha elegido la película
    titulo_elegido = movie_to_check["Titulo"]
    url_detalle_elegida = movie_to_check["URL_Detalle"]

    print(f"\n📽️ Has elegido la película: **{titulo_elegido}**")
    
    # PASO 2: EXTRAER CINES PARA LA PELÍCULA ELEGIDA
    cines_options = extract_cinema_options(url_detalle_elegida)
    
    print("\n" + "="*70)
    print(f"🏢 Paso 2: Cines y Formatos disponibles para '{titulo_elegido}' 🏢")
    print("="*70)

    if isinstance(cines_options, list):
        if cines_options:
            for cine in cines_options:
                print(f" - **{cine['Nombre_Cine']}**: {cine['Formatos']}")
        else:
            print(f"No se encontraron cines disponibles para '{titulo_elegido}' en este momento.")
    else:
        # Manejo de errores si la función devuelve un diccionario de error
        print(f"Error al obtener opciones de cine: {cines_options.get('Error')}")

# --- EJECUCIÓN DEL PROGRAMA ---
if __name__ == "__main__":
    simulate_movie_selection_and_cinema_fetch()