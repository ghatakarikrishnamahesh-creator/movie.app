from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

#  🔑 YOUR API KEY
TMDB_API_KEY = "224da7da5ed9d93e9086f74cfa87767d"

print("API KEY:", TMDB_API_KEY)

BASE_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w500"


# 🎬 FORMAT MOVIE
def format_movie(movie):
    return {
        "title": movie.get("title"),
        "year": movie.get("release_date", "N/A")[:4] if movie.get("release_date") else "N/A",
        "rating": movie.get("vote_average", 0),
        "snack_rating": round(movie.get("vote_average", 0) / 2, 1),
        "poster": f"{IMAGE_URL}{movie['poster_path']}" if movie.get("poster_path") else "https://via.placeholder.com/300x450"
    }


# 🔍 FIXED REQUEST FUNCTION
def fetch_data(url, params):
    try:
        response = requests.get(
            url,
            params=params,
            timeout=10,
            verify=False   # 🔥 FIX FOR CONNECTION ERROR
        )
        return response.json()
    except Exception as e:
        print("Error:", e)
        return None


# 🔍 SEARCH
@app.route("/search")
def search():
    name = request.args.get("name")

    if not name:
        return jsonify({"error": "Movie name required"}), 400

    url = f"{BASE_URL}/search/movie"
    params = {
        "api_key": TMDB_API_KEY,
        "query": name,
        "language": "en-US",
        "include_adult": False
    }

    data = fetch_data(url, params)
    print("TMDB RESPONSE:", data)

    if not data or not data.get("results"):
        return jsonify({"found": False})

    return jsonify({
        "found": True,
        "movies": [format_movie(m) for m in data["results"][:10]]
    })


# 🔥 TRENDING
@app.route("/trending")
def trending():
    data = fetch_data(f"{BASE_URL}/trending/movie/day", {"api_key": TMDB_API_KEY})
    return jsonify([format_movie(m) for m in data.get("results", [])[:10]]) if data else []


# 👀 POPULAR
@app.route("/popular")
def popular():
    data = fetch_data(f"{BASE_URL}/movie/popular", {"api_key": TMDB_API_KEY})
    return jsonify([format_movie(m) for m in data.get("results", [])[:10]]) if data else []


# 🎬 LATEST
@app.route("/latest")
def latest():
    data = fetch_data(f"{BASE_URL}/movie/now_playing", {"api_key": TMDB_API_KEY})
    return jsonify([format_movie(m) for m in data.get("results", [])[:10]]) if data else []


# 😄 MOOD
@app.route("/recommend")
def recommend():
    mood = request.args.get("mood", "").lower()

    mood_map = {
        "happy": 35,
        "sad": 18,
        "angry": 28,
        "romantic": 10749
    }

    genre_id = mood_map.get(mood, 28)

    data = fetch_data(
        f"{BASE_URL}/discover/movie",
        {"api_key": TMDB_API_KEY, "with_genres": genre_id}
    )

    return jsonify([format_movie(m) for m in data.get("results", [])[:8]]) if data else []


# 🤖 CHATBOT
@app.route("/chatbot")
def chatbot():
    query = request.args.get("query", "").lower()

    if not query:
        return jsonify({"error": "Query required"}), 400

    genre = 28
    if "thriller" in query:
        genre = 53
    elif "romantic" in query:
        genre = 10749
    elif "comedy" in query:
        genre = 35

    data = fetch_data(
        f"{BASE_URL}/discover/movie",
        {"api_key": TMDB_API_KEY, "with_genres": genre}
    )

    movies = [m["title"] for m in data.get("results", [])[:5]] if data else []

    return jsonify({
        "response": "Try these: " + ", ".join(movies)
    })


# ❤️ HOME
@app.route("/")
def home():
    return jsonify({"message": "Movie Snack API running 🚀"})


if __name__ == "__main__":
    app.run(debug=True)