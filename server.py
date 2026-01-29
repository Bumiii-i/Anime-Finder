from flask import Flask, jsonify, request
import requests
import json
import os

app = Flask(__name__)

# --- LOGIC & DATA MANAGER ---
DATA_FILE = "anime_data.json"

class Anime:
    def __init__(self, title, score, synopsis, url):
        self.title = title
        self.score = score
        self.synopsis = synopsis
        self.url = url

    def to_dict(self):
        return {
            "title": self.title,
            "score": self.score,
            "synopsis": self.synopsis,
            "url": self.url
        }

class AnimeManager:
    def __init__(self):
        self.saved_anime = self.load_from_json()

    def load_from_json(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        return []

    def save_to_json(self):
        with open(DATA_FILE, 'w') as f:
            json.dump(self.saved_anime, f, indent=4)

    def search_jikan(self, query):
        base_url = "https://api.jikan.moe/v4/anime"
        params = {"q": query, "limit": 25}
        
        response = requests.get(base_url, params=params)
        
        if response.status_code == 200:
            data = response.json()['data']
            results = []
            for item in data:
                anime = Anime(
                    title=item['title'],
                    score=item.get('score', 0),
                    synopsis=item.get('synopsis', 'Tidak ada sinopsis'),
                    url=item['url']
                )
                results.append(anime.to_dict())
            return results
        return []

    def save_anime(self, anime_data):
        for item in self.saved_anime:
            if item['url'] == anime_data['url']:
                 return {"status": "error", "message": "Anime sudah ada!"}

        self.saved_anime.append(anime_data)
        self.save_to_json()
        return {"status": "success", "message": f"Berhasil menyimpan {anime_data['title']}"}

    def delete_anime(self, anime_url):
        initial_len = len(self.saved_anime)
        self.saved_anime = [x for x in self.saved_anime if x['url'] != anime_url]
        
        if len(self.saved_anime) < initial_len:
            self.save_to_json()
            return {"status": "success", "message": "Data berhasil dihapus"}
        else:
            return {"status": "error", "message": "Data tidak ditemukan"}

    def get_saved(self):
        return self.saved_anime

manager = AnimeManager()

# --- ROUTES ---

@app.route('/search', methods=['GET'])
def search():
    query = request.args.get('q')
    if not query:
        return jsonify({"error": "Query kosong"}), 400
    return jsonify(manager.search_jikan(query))

@app.route('/save', methods=['POST'])
def save():
    data = request.json
    return jsonify(manager.save_anime(data))

@app.route('/delete', methods=['POST'])
def delete():
    data = request.json
    url_to_delete = data.get('url')
    return jsonify(manager.delete_anime(url_to_delete))

@app.route('/favorites', methods=['GET'])
def favorites():
    return jsonify(manager.get_saved())

if __name__ == '__main__':
    print("Server berjalan di http://127.0.0.1:5000")
    app.run(debug=True, port=5000)