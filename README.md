# 🎬 Proyecto: Cartelera de Cine - Scraper y API Web

### 🧑‍💻 Autor: [Sebastian Falvy]

---

## 3. 📝 Descripción del Proyecto

Este proyecto consiste en un **Web Scraper** desarrollado en Python que extrae información actualizada de la cartelera de cines de una cadena específica (Cinemark Perú). Además, incluye una **API RESTful** simple, construida con el framework **Flask**, para exponer los datos extraídos de manera estructurada (JSON), permitiendo que cualquier aplicación frontend o servicio externo consuma esta información fácilmente.

### Finalidad del Proyecto:
La finalidad principal es demostrar habilidades en la extracción de datos (web scraping), el manejo de estructuras HTML complejas (BeautifulSoup), la construcción de servicios web (Flask) y la separación de lógica (Web Scraper) de la capa de presentación/servicio (API).

### Posibles Usos:
* Creación de una aplicación móvil o web para visualizar la cartelera de cines.
* Integración en sistemas de recomendación de películas.
* Análisis de datos sobre la disponibilidad de cines y formatos de proyección.

---

## 4. 🚀 Funciones y Características

El proyecto está organizado en dos módulos principales (`Proyecto.py` y `App.py`) que ofrecen las siguientes funcionalidades:

### Módulo `Proyecto.py` (Web Scraper)

* **`crawl_movie_list(start_url)`:**
    * **Función:** Rastrea la página principal de la cartelera.
    * **Característica:** Extrae el título, la URL de la página de detalle y la URL del póster de cada película disponible.
    * **Tecnología:** Utiliza `requests` y `BeautifulSoup` con selectores `data-testid` para robustez.
* **`extract_cinema_options(movie_detail_url)`:**
    * **Función:** Visita la URL de detalle de una película.
    * **Característica:** Identifica y extrae los nombres de los cines y los formatos disponibles (2D, REAL 3D, D-BOX, SALA XD) para esa película.
    * **Característica:** Incluye lógica de *parsing* robusta para manejar estructuras HTML dinámicas (uso de `parent.parent` y `role='tabpanel'`).
* **`simulate_movie_selection_and_cinema_fetch()`:**
    * **Función:** Una herramienta de prueba y demostración en la consola.
    * **Característica:** Muestra las películas numeradas y permite al usuario seleccionar una para luego imprimir los cines disponibles.

### Módulo `App.py` (API REST con Flask)

* **Endpoint `/api/peliculas` (GET):**
    * **Función:** Llama a `crawl_movie_list()` y devuelve la cartelera completa.
    * **Respuesta:** JSON (`[{Titulo: "...", URL_Detalle: "..."}, ...]`).
* **Endpoint `/api/cines` (POST):**
    * **Función:** Recibe la `url_detalle` de una película en el cuerpo de la solicitud (JSON) y llama a `extract_cinema_options()`.
    * **Respuesta:** JSON con la lista de cines y formatos disponibles para esa URL específica.
    * **Validación:** Incluye manejo de errores (`400 Bad Request`) si no se proporciona la URL de detalle.

---

## 5. 🖼️ Demostración del Funcionamiento del Proyecto

*(**Nota:** Aquí deberías añadir una imagen o un GIF de la consola mostrando la salida del script `Proyecto.py` o la respuesta JSON de los endpoints de Flask.)*
## 6. 🛠️ Instalación y Uso del Proyecto

Para ejecutar este proyecto, sigue los siguientes pasos:

### Prerrequisitos
Asegúrate de tener Python 3.x instalado.

### Instalación de Dependencias
Este proyecto requiere las siguientes librerías:

```bash
pip install requests beautifulsoup4 flask
Este proyecto es una herramienta versátil que demuestra cómo las técnicas de Web Scraping y el desarrollo de APIs pueden combinarse para transformar datos semi-estructurados de
la web en una fuente de información utilizable para aplicaciones modernas. Su principal importancia radica en la automatización de la recolección de datos y
 la provisión de una interfaz estándar (JSON) para su consumo.
