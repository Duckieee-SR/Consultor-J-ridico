from sentence_transformers import CrossEncoder
import streamlit as st
import torch

_reranker = None

@st.cache_resource(show_spinner=False)
def _load_reranker_model():
    """Carrega o CrossEncoder para a memória apenas uma vez e usa GPU se disponível."""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"🔋 A carregar CrossEncoder (Reranker) no dispositivo: {device.upper()}")
    return CrossEncoder("BAAI/bge-reranker-v2-m3", device=device)

def rerank(query: str, candidatos: list[dict], top_n: int = 10) -> list[dict]:
    global _reranker
    if _reranker is None:
        _reranker = _load_reranker_model()
    
    if not candidatos:
        return []
        
    pares = [(query, c["texto"][:2000]) for c in candidatos]
    
    # Passar batch_size ajuda a acelerar na CPU
    scores = _reranker.predict(pares, batch_size=16)
    
    ordenados = sorted(zip(scores, candidatos), key=lambda x: x[0], reverse=True)
    return [c for _, c in ordenados[:top_n]]