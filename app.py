"""PickFlix - Smart Recommendation System
Run this file in Visual Studio 2022 to start the app.
Then open http://127.0.0.1:5000 in your browser.
"""

import os
import requests
import urllib3
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

# SSL 인증서 검증 비활성화 (네트워크 환경 이슈 해결)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
requests.packages.urllib3.disable_warnings()

load_dotenv()

app = Flask(__name__)

# API Keys
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "") or "5e15a8345f29550787eb88d89929f238"
SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID", "") or "7ef6ba6803af4e2b9ce7737fb74e0158"
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET", "") or "9f657ae60b9b44ada9026f2b9ed08f78"

TMDB_BASE_URL = "https://api.themoviedb.org/3"
SPOTIFY_TOKEN_URL = "https://accounts.spotify.com/api/token"
SPOTIFY_API_URL = "https://api.spotify.com/v1"


# ─── Spotify Auth ───────────────────────────────────────────────
def get_spotify_token():
    """Get Spotify access token using Client Credentials flow."""
    if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
        return None
    resp = requests.post(
        SPOTIFY_TOKEN_URL,
        data={"grant_type": "client_credentials"},
        auth=(SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET),
        timeout=10,
        verify=False,
    )
    if resp.status_code == 200:
        return resp.json().get("access_token")
    return None


# ─── TMDB Helpers ───────────────────────────────────────────────
def search_movies_by_keyword(keyword: str, limit: int = 5):
    """Search movies by keyword (genre, director name, keyword, etc.)."""
    if not TMDB_API_KEY:
        return {"error": "TMDB API 키가 설정되지 않았습니다. .env 파일을 확인하세요."}

    try:
        # Try searching by keyword first
        url = f"{TMDB_BASE_URL}/search/movie"
        params = {"api_key": TMDB_API_KEY, "query": keyword, "language": "ko-KR", "page": 1}
        resp = requests.get(url, params=params, timeout=10, verify=False)

        if resp.status_code != 200:
            return {"error": f"TMDB API 오류: {resp.status_code}"}

        results = resp.json().get("results", [])[:limit]
        movies = []
        for i, movie in enumerate(results, 1):
            movies.append({
                "rank": i,
                "title": movie.get("title", "Unknown"),
                "original_title": movie.get("original_title", ""),
                "year": movie.get("release_date", "")[:4],
                "rating": movie.get("vote_average", 0),
                "overview": movie.get("overview", "")[:100],
                "poster": f"https://image.tmdb.org/t/p/w300{movie['poster_path']}" if movie.get("poster_path") else None,
                "genre_ids": movie.get("genre_ids", []),
            })
        return {"movies": movies, "query": keyword}
    except Exception as e:
        return {"error": f"연결 오류: {str(e)}"}


def discover_movies_by_genre(genre_id: int, limit: int = 5):
    """Discover movies by genre ID."""
    if not TMDB_API_KEY:
        return {"error": "TMDB API 키가 설정되지 않았습니다."}

    try:
        url = f"{TMDB_BASE_URL}/discover/movie"
        params = {
            "api_key": TMDB_API_KEY,
            "with_genres": genre_id,
            "sort_by": "vote_average.desc",
            "vote_count.gte": 100,
            "language": "ko-KR",
            "page": 1,
        }
        resp = requests.get(url, params=params, timeout=10, verify=False)
        if resp.status_code != 200:
            return {"error": f"TMDB API 오류: {resp.status_code}"}

        results = resp.json().get("results", [])[:limit]
        movies = []
        for i, movie in enumerate(results, 1):
            movies.append({
                "rank": i,
                "title": movie.get("title", "Unknown"),
                "original_title": movie.get("original_title", ""),
                "year": movie.get("release_date", "")[:4],
                "rating": movie.get("vote_average", 0),
                "overview": movie.get("overview", "")[:100],
                "poster": f"https://image.tmdb.org/t/p/w300{movie['poster_path']}" if movie.get("poster_path") else None,
            })
        return {"movies": movies}
    except Exception as e:
        return {"error": f"연결 오류: {str(e)}"}


def search_person_movies(person_name: str, limit: int = 5):
    """Search movies by director or actor name."""
    if not TMDB_API_KEY:
        return {"error": "TMDB API 키가 설정되지 않았습니다."}

    # Find person
    url = f"{TMDB_BASE_URL}/search/person"
    params = {"api_key": TMDB_API_KEY, "query": person_name, "language": "ko-KR"}
    resp = requests.get(url, params=params, timeout=10, verify=False)
    if resp.status_code != 200:
        return {"error": f"TMDB API 오류: {resp.status_code}"}

    persons = resp.json().get("results", [])
    if not persons:
        return {"movies": [], "query": person_name}

    person = persons[0]
    person_id = person["id"]

    # Get their movies
    url = f"{TMDB_BASE_URL}/person/{person_id}/movie_credits"
    params = {"api_key": TMDB_API_KEY, "language": "ko-KR"}
    resp = requests.get(url, params=params, timeout=10, verify=False)
    if resp.status_code != 200:
        return {"error": f"TMDB API 오류: {resp.status_code}"}

    credits = resp.json()
    # Combine cast and crew, sort by rating
    all_movies = credits.get("cast", []) + credits.get("crew", [])
    # Deduplicate by id
    seen = set()
    unique_movies = []
    for m in all_movies:
        if m["id"] not in seen:
            seen.add(m["id"])
            unique_movies.append(m)

    # Sort by vote_average descending
    unique_movies.sort(key=lambda x: x.get("vote_average", 0), reverse=True)
    results = unique_movies[:limit]

    movies = []
    for i, movie in enumerate(results, 1):
        movies.append({
            "rank": i,
            "title": movie.get("title", "Unknown"),
            "original_title": movie.get("original_title", ""),
            "year": movie.get("release_date", "")[:4],
            "rating": movie.get("vote_average", 0),
            "overview": movie.get("overview", "")[:100],
            "poster": f"https://image.tmdb.org/t/p/w300{movie['poster_path']}" if movie.get("poster_path") else None,
        })
    return {"movies": movies, "query": person_name, "person": person.get("name", "")}


# ─── iTunes Music Search ────────────────────────────────────────
def search_music(keyword: str, limit: int = 5):
    """Search music tracks by keyword using iTunes API (no API key needed)."""
    try:
        url = "https://itunes.apple.com/search"
        params = {
            "term": keyword,
            "media": "music",
            "limit": limit,
            "country": "KR",
        }
        resp = requests.get(url, params=params, timeout=10, verify=False)

        if resp.status_code != 200:
            return {"error": f"음악 검색 오류: {resp.status_code}"}

        results = resp.json().get("results", [])
        tracks = []
        for i, track in enumerate(results, 1):
            tracks.append({
                "rank": i,
                "title": track.get("trackName", "Unknown"),
                "artist": track.get("artistName", ""),
                "album": track.get("collectionName", ""),
                "cover": track.get("artworkUrl100", "").replace("100x100", "300x300") if track.get("artworkUrl100") else None,
                "preview_url": track.get("previewUrl"),
                "spotify_url": track.get("trackViewUrl", ""),
                "popularity": 0,
            })
        return {"tracks": tracks, "query": keyword}
    except Exception as e:
        return {"error": f"연결 오류: {str(e)}"}


# ─── Genre Mappings ─────────────────────────────────────────────
TMDB_GENRES = {
    "액션": 28, "모험": 12, "애니메이션": 16, "코미디": 35,
    "범죄": 80, "다큐멘터리": 99, "드라마": 18, "가족": 10751,
    "판타지": 14, "역사": 36, "공포": 27, "음악": 10402,
    "미스터리": 9648, "로맨스": 10749, "SF": 878, "스릴러": 53,
    "전쟁": 10752, "서부": 37,
    "action": 28, "adventure": 12, "animation": 16, "comedy": 35,
    "crime": 80, "documentary": 99, "drama": 18, "family": 10751,
    "fantasy": 14, "history": 36, "horror": 27, "music": 10402,
    "mystery": 9648, "romance": 10749, "sci-fi": 878, "thriller": 53,
    "war": 10752, "western": 37,
}


# ─── Routes ─────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/recommend", methods=["POST"])
def recommend():
    data = request.get_json()
    keyword = data.get("keyword", "").strip()
    category = data.get("category", "movie")  # "movie" or "music"

    if not keyword:
        return jsonify({"error": "키워드를 입력해주세요."}), 400

    if category == "movie":
        # Check if keyword is a known genre
        genre_id = TMDB_GENRES.get(keyword.lower())
        if genre_id:
            result = discover_movies_by_genre(genre_id)
        else:
            # Try person search first, then keyword search
            result = search_movies_by_keyword(keyword)
            if not result.get("movies"):
                result = search_person_movies(keyword)
        return jsonify(result)

    elif category == "music":
        result = search_music(keyword)
        return jsonify(result)

    return jsonify({"error": "올바른 카테고리를 선택해주세요."}), 400


@app.route("/api/genres")
def get_genres():
    """Return available genre list."""
    movie_genres = ["액션", "모험", "애니메이션", "코미디", "범죄", "다큐멘터리",
                    "드라마", "가족", "판타지", "역사", "공포", "음악",
                    "미스터리", "로맨스", "SF", "스릴러", "전쟁", "서부"]
    music_genres = ["K-Pop", "Hip-Hop", "R&B", "Jazz", "Classical", "Rock",
                    "Pop", "Electronic", "Indie", "Metal", "Soul", "Blues",
                    "Country", "Reggae", "Latin", "Lo-Fi"]
    return jsonify({"movie_genres": movie_genres, "music_genres": music_genres})


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  PickFlix - Smart Recommendation System")
    print("  http://127.0.0.1:5000 에서 실행 중")
    print("=" * 50 + "\n")
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
