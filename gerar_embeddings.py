import json
import numpy as np
from sentence_transformers import SentenceTransformer
import time

import sys

def flatten_tree(node, flat_list):
    """Transforma a árvore JSON em uma lista reta para facilitar o processamento."""
    flat_list.append({
        "path": node["path"],
        "name": node["name"],
        "tags": node.get("tags", []),
        "type": node.get("type", "unknown")
    })
    for child in node.get("children", []):
        flatten_tree(child, flat_list)

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    print("=== Gerador de Embeddings do Nexus ===")
    print("Carregando dados_enriquecidos.json...")
    
    try:
        with open("dados_enriquecidos.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Erro: dados_enriquecidos.json não encontrado. Rode o ontologia.py primeiro.")
        return
    
    flat_data = []
    flatten_tree(data, flat_data)
    
    texts = []
    paths = []
    
    # Preparar o texto que será transformado em matemática.
    # Ex: "Beriam_logo_v2.png beriam marketing logo asset-visual"
    for item in flat_data:
        text = f"{item['name']} {' '.join(item['tags'])}"
        texts.append(text)
        paths.append(item["path"])
    
    print(f"Total de itens na ontologia: {len(texts)}")
    
    print("\nCarregando modelo leve all-MiniLM-L6-v2...")
    print("(O download do modelo pode demorar alguns segundos na primeira vez)")
    
    # O modelo all-MiniLM é ótimo para palavras e frases curtas e roda na 1660 Super com folga.
    # normalize_embeddings=True ajuda a calcular a Similaridade do Cosseno mais rápido depois.
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    print("\nGerando vetores matemáticos na GPU...")
    print("Para 140k arquivos numa GTX 1660 Super, isso deve levar menos de 2 minutos.")
    start_time = time.time()
    
    # Batch size 256 ou 512 é excelente para 6GB VRAM
    embeddings = model.encode(texts, batch_size=512, show_progress_bar=True, normalize_embeddings=True)
    
    end_time = time.time()
    print(f"\n[SUCESSO] Embeddings gerados em {end_time - start_time:.2f} segundos!")
    
    print("Salvando embeddings.npy e paths.json para acesso rápido da API...")
    np.save("embeddings.npy", embeddings)
    with open("paths.json", "w", encoding="utf-8") as f:
        json.dump(paths, f, ensure_ascii=False)
        
    print("Tudo pronto! Agora o backend_api.py pode carregar isso em frações de segundo.")

if __name__ == "__main__":
    main()
