# Contenido de 'app.py' (Ejemplo con Flask)
from flask import Flask, jsonify, render_template, request
from Proyecto import crawl_movie_list, extract_cinema_options # Importa tus funciones
import json

app = Flask(__name__)
# URL de inicio definida en Proyecto.py
from Proyecto import URL_INICIO, BASE_URL 

@app.route('/')
def index():
    # Renderiza el archivo HTML del frontend
    return render_template('index.html')

@app.route('/api/peliculas', methods=['GET'])
def get_movies():
    """Endpoint para obtener la lista de películas."""
    movie_list = crawl_movie_list(URL_INICIO)
    # Devolvemos la lista de películas como JSON
    return jsonify(movie_list)

@app.route('/api/cines', methods=['POST'])
def get_cinemas_for_movie():
    """Endpoint para obtener los cines de una película específica."""
    data = request.json
    movie_url = data.get('url_detalle')
    
    if not movie_url:
        return jsonify({"error": "Falta la URL de detalle de la película"}), 400

    cinema_options = extract_cinema_options(movie_url)
    return jsonify(cinema_options)

if __name__ == '__main__':
    # Es recomendable usar un scheduler si el scraping es intensivo
    # para no hacerlo en cada solicitud.
    app.run(debug=True)