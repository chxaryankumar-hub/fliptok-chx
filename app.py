from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
import yt_dlp

app = Flask(__name__)
CORS(app)

SAAVN_API = "https://saavn.dev/api"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/trending")
def trending():
    tracks = []
    try:
        res = requests.get(f"{SAAVN_API}/search/songs", params={"query": "hindi trending songs", "limit": 20}, timeout=8)
        data = res.json()
        for item in data.get("data", {}).get("results", []):
            dl_urls = item.get("downloadUrl", [])
            audio_url = dl_urls[-1]["url"] if dl_urls else ""
            imgs = item.get("image", [])
            img_url = imgs[-1]["url"] if imgs else ""
            artists = ", ".join([a["name"] for a in item.get("artists", {}).get("primary", [])])
            if audio_url:
                tracks.append({
                    "id": item.get("id"),
                    "title": item.get("name", "Unknown"),
                    "artist": artists or "Unknown Artist",
                    "image": img_url,
                    "url": audio_url,
                    "source": "JioSaavn"
                })
    except Exception as e:
        print("Trending error:", e)
    return jsonify({"tracks": tracks})

@app.route("/api/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"tracks": []})

    tracks = []

    # 1. JioSaavn / Saavn Search
    try:
        res = requests.get(f"{SAAVN_API}/search/songs", params={"query": q, "limit": 12}, timeout=8)
        data = res.json()
        for item in data.get("data", {}).get("results", []):
            dl_urls = item.get("downloadUrl", [])
            audio_url = dl_urls[-1]["url"] if dl_urls else ""
            imgs = item.get("image", [])
            img_url = imgs[-1]["url"] if imgs else ""
            artists = ", ".join([a["name"] for a in item.get("artists", {}).get("primary", [])])
            if audio_url:
                tracks.append({
                    "id": item.get("id"),
                    "title": item.get("name", "Unknown"),
                    "artist": artists or "JioSaavn",
                    "image": img_url,
                    "url": audio_url,
                    "source": "JioSaavn"
                })
    except Exception as e:
        print("Saavn search error:", e)

    # 2. YouTube Search fallback/combined
    try:
        ydl_opts = {
            "format": "bestaudio/best",
            "noplaylist": True,
            "quiet": True,
            "extract_flat": False,
            "default_search": "ytsearch5"
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(q, download=False)
            for entry in info.get("entries", []):
                if entry and entry.get("url"):
                    tracks.append({
                        "id": entry.get("id"),
                        "title": entry.get("title", "YouTube Track"),
                        "artist": entry.get("uploader", "YouTube"),
                        "image": entry.get("thumbnail", ""),
                        "url": entry.get("url"),
                        "source": "YouTube"
                    })
    except Exception as e:
        print("YT search error:", e)

    return jsonify({"tracks": tracks})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
                      
