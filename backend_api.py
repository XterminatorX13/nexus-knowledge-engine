import os
import json
import numpy as np
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sentence_transformers import SentenceTransformer
import uvicorn

app = FastAPI(title="Nexus Semantic Engine API")

# Permitir acesso do frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

print("=== Inicializando Nexus Semantic Backend ===")

# 1. Carregar Modelo
print("Carregando modelo SentenceTransformer...")
# Usamos o mesmo modelo usado para gerar os embeddings
model = SentenceTransformer('all-MiniLM-L6-v2')

# 2. Carregar Vetores Pré-Calculados
print("Carregando embeddings.npy e paths.json na memória RAM...")
try:
    file_embeddings = np.load("embeddings.npy")
    with open("paths.json", "r", encoding="utf-8") as f:
        file_paths = json.load(f)
    print(f"Sucesso! {len(file_paths)} arquivos indexados.")
except FileNotFoundError:
    print("AVISO: embeddings.npy ou paths.json não encontrados.")
    print("Você deve rodar 'python gerar_embeddings.py' primeiro!")
    file_embeddings = np.array([])
    file_paths = []

# --- ROTAS DE API ---

@app.get("/api/search")
def semantic_search(q: str = Query(..., description="A busca em texto livre"), top_k: int = 50):
    if len(file_embeddings) == 0:
        return {"error": "Embeddings não calculados.", "results": []}
    
    # Transformar a busca do usuário no mesmo espaço matemático
    query_vector = model.encode([q], normalize_embeddings=True)[0]
    
    # Calcular Similaridade do Cosseno (Multiplicação de Matrizes na CPU é instantânea)
    # Como os vetores já estão normalizados, dot product == cosine similarity
    similarities = np.dot(file_embeddings, query_vector)
    
    # Obter os índices dos Top K maiores valores
    # Usamos argpartition para ser extremamente rápido (evita ordenar tudo)
    if len(similarities) > top_k:
        top_indices = np.argpartition(similarities, -top_k)[-top_k:]
        # Ordenar os top K (argpartition não garante ordem)
        top_indices = top_indices[np.argsort(similarities[top_indices])[::-1]]
    else:
        top_indices = np.argsort(similarities)[::-1]
    
    results = []
    for idx in top_indices:
        # Só retorna resultados se tiver alguma relevância matemática
        if similarities[idx] > 0.15: 
            results.append({
                "path": file_paths[idx],
                "score": round(float(similarities[idx]), 3)
            })
            
    return {"query": q, "results": results}

# --- SERVIR ARQUIVOS ESTÁTICOS (FRONTEND) ---

# Rotas diretas para os arquivos principais do diretório raiz
@app.get("/")
def serve_index():
    return FileResponse("index.html")

@app.get("/{filename}")
def serve_root_files(filename: str):
    if os.path.exists(filename) and os.path.isfile(filename):
        return FileResponse(filename)
    return {"error": "File not found"}

if __name__ == "__main__":
    print("\nIniciando servidor na porta 8080...")
    print("Acesse: http://localhost:8080")
    # Rodar com uvicorn
    uvicorn.run("backend_api:app", host="127.0.0.1", port=8080, reload=True)
