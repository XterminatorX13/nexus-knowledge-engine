import os

# Fix style.css
with open("style.css", "a", encoding="utf-8") as f:
    f.write("\n.search-input-wrapper { display: flex; align-items: center; background: rgba(0,0,0,0.2); border: 1px solid var(--border-glass); border-radius: 8px; transition: var(--transition); padding-right: 4px; }\n.search-input-wrapper:focus-within { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(88,166,255,0.15); }\n.search-input-wrapper input { border: none; background: transparent; padding: 0.65rem 0.85rem; width: 100%; color: var(--text-primary); outline: none; }\n.search-input-wrapper input:focus { box-shadow: none; }\n.ai-mode-btn { background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); color: var(--text-secondary); border-radius: 6px; padding: 0.3rem 0.6rem; cursor: pointer; display: flex; align-items: center; gap: 4px; font-size: 0.75rem; transition: var(--transition); }\n.ai-mode-btn:hover { background: rgba(255,255,255,0.1); color: var(--text-primary); }\n.ai-mode-btn.active { background: rgba(210, 168, 255, 0.2); color: var(--accent-purple); border-color: var(--accent-purple); box-shadow: 0 0 10px rgba(210, 168, 255, 0.3); }\n.ai-mode-btn .ai-icon { font-size: 0.8rem; }\n.semantic-score { font-size: 0.65rem; color: var(--accent-purple); border: 1px solid var(--accent-purple); padding: 2px 4px; border-radius: 4px; margin-left: auto; }\n")

# Fix index.html
with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()
html = html.replace(
    '<input type="text" id="searchInput" placeholder="Buscar... (+tag1 +tag2)" autocomplete="off">',
    '''<div class="search-input-wrapper">
                <input type="text" id="searchInput" placeholder="Buscar por nome ou tag (+tag)..." autocomplete="off">
                <button id="ai-mode-btn" class="ai-mode-btn" title="Ativar Busca Semântica por I.A.">
                    <span class="ai-icon">✨</span> I.A.
                </button>
            </div>'''
)
with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

# Fix app.js
with open("app.js", "r", encoding="utf-8") as f:
    js = f.read()

original_js = '''// Search
document.getElementById("searchInput").addEventListener("input", (e) => {
    const query = e.target.value.trim().toLowerCase();

    if (!query) {
        activeTagFilters = [];
        renderMainPanel();
        return;
    }

    // Parse "+tag1 +tag2" syntax
    const tagMatches = query.match(/\\+(\\S+)/g);
    if (tagMatches) {
        activeTagFilters = tagMatches.map(m => m.slice(1));
        renderMainPanel();
        return;
    }

    // Fuzzy search by name
    const results = allFiles.filter(f => f.name.toLowerCase().includes(query) || (f.tags || []).some(t => t.includes(query)));
    const container = document.getElementById("contentPreview");
    renderActiveFilters();
    document.getElementById("activeFilters").innerHTML = `<span class="filter-label">${results.length} resultados para "${query}"</span>`;

    if (currentView === "gallery") {
        renderGallery(container, results);
    } else {
        renderList(container, results);
    }
});'''

new_js = '''// AI Mode Toggle
let aiModeActive = false;
const aiModeBtn = document.getElementById("ai-mode-btn");
const searchInput = document.getElementById("searchInput");

aiModeBtn.addEventListener("click", () => {
    aiModeActive = !aiModeActive;
    aiModeBtn.classList.toggle("active", aiModeActive);
    searchInput.placeholder = aiModeActive 
        ? "Digite e aperte Enter para Busca Semântica..." 
        : "Buscar por nome ou tag (+tag)...";
});

// Busca Semântica via API (Backend Python)
searchInput.addEventListener("keydown", async (e) => {
    if (aiModeActive && e.key === "Enter") {
        const query = e.target.value.trim();
        if (!query) return renderMainPanel();

        const container = document.getElementById("contentPreview");
        container.innerHTML = `<div class="empty-state"><div class="empty-icon">✨</div><h3>Pensando...</h3><p>Calculando a distância vetorial no espaço semântico...</p></div>`;
        
        try {
            const resp = await fetch(`/api/search?q=${encodeURIComponent(query)}&top_k=50`);
            const data = await resp.json();
            
            if (data.error) {
                showToast("Erro: " + data.error);
                return renderMainPanel();
            }

            const pathMap = new Map(allFiles.map(f => [f.path, f]));
            const results = data.results.map(r => {
                const f = pathMap.get(r.path);
                if (f) return { ...f, name: `[${r.score}] ${f.name}` }; // Append score to name visually
                return null;
            }).filter(f => f !== null);

            renderActiveFilters();
            document.getElementById("activeFilters").innerHTML = `<span class="filter-label">🔮 Top ${results.length} similaridades para "${query}"</span>`;

            if (currentView === "gallery") renderGallery(container, results);
            else renderList(container, results);
            
        } catch (err) {
            showToast("Erro ao contatar a API. O backend Python está rodando?");
            renderMainPanel();
        }
    }
});

// Search Convencional (Regex/Fuzzy)
searchInput.addEventListener("input", (e) => {
    if (aiModeActive) return; // Ignora se o modo IA estiver ligado

    const query = e.target.value.trim().toLowerCase();

    if (!query) {
        activeTagFilters = [];
        renderMainPanel();
        return;
    }

    // Parse "+tag1 +tag2" syntax
    const tagMatches = query.match(/\\+(\\S+)/g);
    if (tagMatches) {
        activeTagFilters = tagMatches.map(m => m.slice(1));
        renderMainPanel();
        return;
    }

    // Fuzzy search by name
    const results = allFiles.filter(f => f.name.toLowerCase().includes(query) || (f.tags || []).some(t => t.includes(query)));
    const container = document.getElementById("contentPreview");
    renderActiveFilters();
    document.getElementById("activeFilters").innerHTML = `<span class="filter-label">${results.length} resultados para "${query}"</span>`;

    if (currentView === "gallery") {
        renderGallery(container, results);
    } else {
        renderList(container, results);
    }
});'''

js = js.replace(original_js, new_js)
with open("app.js", "w", encoding="utf-8") as f:
    f.write(js)
print("Arquivos atualizados via script Python com UTF-8 garantido!")
