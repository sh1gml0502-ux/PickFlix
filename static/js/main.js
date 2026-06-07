// PickFlix - Main JavaScript

let currentCategory = "movie";

// ─── Init ───────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
    loadGenres();
    updateHints();

    // Enter key search
    document.getElementById("searchInput").addEventListener("keydown", (e) => {
        if (e.key === "Enter") performSearch();
    });
    document.getElementById("navSearchInput").addEventListener("keydown", (e) => {
        if (e.key === "Enter") quickSearch();
    });
});

// ─── Tab Switching ──────────────────────────────────────
function switchTab(category) {
    currentCategory = category;
    document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
    document.querySelector(`.tab[data-category="${category}"]`).classList.add("active");
    updateHints();
    document.getElementById("searchInput").placeholder = 
        category === "movie" 
            ? "Enter a genre, director, or keyword..." 
            : "Enter a genre, artist, or keyword...";
}

function updateHints() {
    const hints = currentCategory === "movie"
        ? ["액션", "봉준호", "Nolan", "SF", "로맨스", "Tarantino"]
        : ["K-Pop", "Jazz", "Lo-Fi", "BTS", "Classical", "Hip-Hop"];
    
    const container = document.getElementById("hintTags");
    container.innerHTML = hints.map(h => 
        `<span class="hint-tag" onclick="searchWithHint('${h}')">${h}</span>`
    ).join("");
}

// ─── Search ─────────────────────────────────────────────
function performSearch() {
    const keyword = document.getElementById("searchInput").value.trim();
    if (!keyword) return;
    doSearch(keyword, currentCategory);
}

function quickSearch() {
    const keyword = document.getElementById("navSearchInput").value.trim();
    if (!keyword) return;
    doSearch(keyword, "movie");
}

function searchWithHint(hint) {
    document.getElementById("searchInput").value = hint;
    doSearch(hint, currentCategory);
}

function searchGenre(genre, category) {
    currentCategory = category;
    document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
    document.querySelector(`.tab[data-category="${category}"]`).classList.add("active");
    document.getElementById("searchInput").value = genre;
    doSearch(genre, category);
    document.getElementById("searchSection").scrollIntoView({ behavior: "smooth" });
}

async function doSearch(keyword, category) {
    const overlay = document.getElementById("loadingOverlay");
    overlay.style.display = "flex";

    try {
        const resp = await fetch("/api/recommend", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ keyword, category })
        });
        const data = await resp.json();

        if (data.error) {
            showError(data.error);
            return;
        }

        if (category === "movie") {
            renderMovies(data.movies || [], keyword, data.person);
        } else {
            renderTracks(data.tracks || [], keyword);
        }
    } catch (err) {
        showError("서버에 연결할 수 없습니다. 앱이 실행 중인지 확인하세요.");
    } finally {
        overlay.style.display = "none";
    }
}

// ─── Render Results ─────────────────────────────────────
function renderMovies(movies, query, person) {
    const section = document.getElementById("resultsSection");
    const title = document.getElementById("resultsTitle");
    const grid = document.getElementById("resultsGrid");

    if (movies.length === 0) {
        title.textContent = `"${query}" 검색 결과가 없습니다`;
        grid.innerHTML = `<p style="grid-column:1/-1;text-align:center;color:var(--text-muted);">다른 키워드로 다시 검색해보세요.</p>`;
        section.style.display = "block";
        section.scrollIntoView({ behavior: "smooth" });
        return;
    }

    const label = person ? `${person} 영화 Top ${movies.length}` : `"${query}" 영화 추천 Top ${movies.length}`;
    title.textContent = label;

    grid.innerHTML = movies.map(m => `
        <div class="result-card">
            <span class="result-card-rank">${m.rank}</span>
            ${m.poster 
                ? `<img class="result-card-img" src="${m.poster}" alt="${m.title}" loading="lazy">`
                : `<div class="result-card-img-placeholder">🎬</div>`
            }
            <div class="result-card-body">
                <div class="result-card-title">${m.title}</div>
                <div class="result-card-meta">${m.year || ""}${m.original_title && m.original_title !== m.title ? " · " + m.original_title : ""}</div>
                <div class="result-card-rating">★ ${m.rating ? m.rating.toFixed(1) : "N/A"}</div>
            </div>
        </div>
    `).join("");

    section.style.display = "block";
    section.scrollIntoView({ behavior: "smooth" });
}

function renderTracks(tracks, query) {
    const section = document.getElementById("resultsSection");
    const title = document.getElementById("resultsTitle");
    const grid = document.getElementById("resultsGrid");

    if (tracks.length === 0) {
        title.textContent = `"${query}" 검색 결과가 없습니다`;
        grid.innerHTML = `<p style="grid-column:1/-1;text-align:center;color:var(--text-muted);">다른 키워드로 다시 검색해보세요.</p>`;
        section.style.display = "block";
        section.scrollIntoView({ behavior: "smooth" });
        return;
    }

    title.textContent = `"${query}" 음악 추천 Top ${tracks.length}`;

    grid.innerHTML = tracks.map(t => `
        <div class="result-card">
            <span class="result-card-rank">${t.rank}</span>
            ${t.cover 
                ? `<img class="result-card-img" src="${t.cover}" alt="${t.title}" loading="lazy" style="aspect-ratio:1/1;">`
                : `<div class="result-card-img-placeholder" style="aspect-ratio:1/1;">🎵</div>`
            }
            <div class="result-card-body">
                <div class="result-card-title">${t.title}</div>
                <div class="result-card-meta">${t.artist}</div>
                <div class="result-card-meta">${t.album}</div>
                ${t.spotify_url ? `<a href="${t.spotify_url}" target="_blank" style="font-size:11px;color:var(--accent);text-decoration:none;">Spotify에서 듣기 →</a>` : ""}
            </div>
        </div>
    `).join("");

    section.style.display = "block";
    section.scrollIntoView({ behavior: "smooth" });
}

function showError(message) {
    const section = document.getElementById("resultsSection");
    const title = document.getElementById("resultsTitle");
    const grid = document.getElementById("resultsGrid");

    title.textContent = "오류 발생";
    grid.innerHTML = `<p style="grid-column:1/-1;text-align:center;color:var(--accent);padding:40px;">${message}</p>`;
    section.style.display = "block";
    section.scrollIntoView({ behavior: "smooth" });
}

// ─── Genres ─────────────────────────────────────────────
async function loadGenres() {
    try {
        const resp = await fetch("/api/genres");
        const data = await resp.json();

        const movieGrid = document.getElementById("movieGenres");
        movieGrid.innerHTML = data.movie_genres.map(g =>
            `<span class="genre-pill" onclick="searchGenre('${g}', 'movie')">${g}</span>`
        ).join("");

        const musicGrid = document.getElementById("musicGenres");
        musicGrid.innerHTML = data.music_genres.map(g =>
            `<span class="genre-pill" onclick="searchGenre('${g}', 'music')">${g}</span>`
        ).join("");
    } catch (e) {
        console.error("Failed to load genres:", e);
    }
}

function showGenreCategory(cat) {
    document.querySelectorAll(".genre-tab").forEach(t => t.classList.remove("active"));
    event.target.classList.add("active");
    document.getElementById("movieGenres").style.display = cat === "movie" ? "flex" : "none";
    document.getElementById("musicGenres").style.display = cat === "music" ? "flex" : "none";
}

// ─── Helpers ────────────────────────────────────────────
function scrollToSearch() {
    document.getElementById("searchSection").scrollIntoView({ behavior: "smooth" });
    setTimeout(() => document.getElementById("searchInput").focus(), 500);
}

function showHowItWorks() {
    alert("1. 카테고리를 선택합니다 (영화 또는 음악)\n2. 장르, 감독, 가수 등 키워드를 입력합니다\n3. AI가 Top 5 추천을 제공합니다!");
}
