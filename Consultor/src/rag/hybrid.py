import numpy as np
from rapidbm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
import streamlit as st
import torch

_bm25 = None
_corpus_ids: list[str] = []
_corpus_textos: list[str] = []
_embeddings = None
_model = None

# Função auxiliar para detetar se há GPU disponível
def get_device():
    return "cuda" if torch.cuda.is_available() else "cpu"

@st.cache_resource(show_spinner=False)
def _load_embedding_model():
    """Carrega o BGE-M3 para a memória apenas uma vez e usa GPU se disponível."""
    device = get_device()
    print(f"🔋 A carregar modelo de embeddings no dispositivo: {device.upper()}")
    return SentenceTransformer("BAAI/bge-m3", device=device)

# É ALTAMENTE recomendado fazer cache do índice INTEIRO,
# pois calcular os embeddings de 1277 artigos demora imenso tempo.
@st.cache_resource(show_spinner=False)
def _build_hybrid_index(nos_artigos_json: str):
    """
    Recebe os nós em formato string (para o cache do Streamlit poder fazer o hash)
    e constrói o índice BM25 + Embeddings.
    """
    import json
    nos_artigos = json.loads(nos_artigos_json)
    
    print("🧮 A construir o índice Híbrido (BM25 + Embeddings)... Isto só acontece 1 vez.")
    corpus_ids = [n["id"] for n in nos_artigos]
    corpus_textos = [n["texto"] for n in nos_artigos]
    
    # BM25
    tokenized = [t.lower().split() for t in corpus_textos]
    bm25 = BM25Okapi(tokenized)
    
    # Embeddings
    model = _load_embedding_model()
    embeddings = model.encode(corpus_textos, normalize_embeddings=True, show_progress_bar=False)
    
    return bm25, corpus_ids, corpus_textos, embeddings

def construir_indice(nos_artigos: list[dict]):
    global _bm25, _corpus_ids, _corpus_textos, _embeddings, _model
    
    # O Streamlit exige que os argumentos do cache sejam "hasheáveis".
    # Convertemos a lista de dicts para JSON string.
    import json
    nos_artigos_json = json.dumps(nos_artigos, ensure_ascii=False)
    
    _bm25, _corpus_ids, _corpus_textos, _embeddings = _build_hybrid_index(nos_artigos_json)
    _model = _load_embedding_model()

def busca_hibrida(query: str, k: int = 15, rrf_k: int = 60) -> list[str]:
    scores_bm25 = _bm25.get_scores(query.lower().split())
    idx_bm25 = np.argsort(scores_bm25)[::-1]

    q_emb = _model.encode(query, normalize_embeddings=True)
    scores_dense = _embeddings @ q_emb
    idx_dense = np.argsort(scores_dense)[::-1]

    rrf: dict[str, float] = {}
    for rank, idx in enumerate(idx_bm25):
        rrf[_corpus_ids[idx]] = rrf.get(_corpus_ids[idx], 0) + 1.0 / (rrf_k + rank)
    for rank, idx in enumerate(idx_dense):
        rrf[_corpus_ids[idx]] = rrf.get(_corpus_ids[idx], 0) + 1.0 / (rrf_k + rank)

    return sorted(rrf, key=rrf.get, reverse=True)[:k]