from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
import requests
import json
from typing import List

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"  # compact model, good tradeoff

class Retriever:
    def __init__(self, embed_model_name=EMBED_MODEL_NAME):
        self.embed_model = SentenceTransformer(embed_model_name)
        self.index = None
        self.docs = []  # list of dicts {"text":..., "meta":...}
        self.dim = self.embed_model.get_sentence_embedding_dimension()

    def add_documents(self, texts: List[str], meta: dict=None):
        if not texts:
            return
        metas = [meta or {} for _ in texts]
        vecs = self.embed_model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
        for t, m in zip(texts, metas):
            self.docs.append({"text": t, "meta": m})
        if self.index is None:
            self.index = faiss.IndexFlatL2(self.dim)
            self.index.add(vecs)
        else:
            self.index.add(vecs)

    def retrieve(self, query: str, top_k=5):
        qv = self.embed_model.encode([query], convert_to_numpy=True)
        if self.index is None or self.index.ntotal == 0:
            return []
        D, I = self.index.search(qv, top_k)
        results = []
        for i in I[0]:
            if i < len(self.docs):
                results.append(self.docs[i])
        return results

    def list_documents(self, limit=10):
        return self.docs[:limit]

    def get_all_text(self):
        return [d["text"] for d in self.docs]

def generate_answer(question: str, retrieved: List[dict], ollama_url="http://localhost:11434"):
    context = "\n\n---\n\n".join([f"SOURCE: {d.get('meta',{}).get('source','unknown')}\n{d.get('text')}" for d in retrieved])
    prompt = f"""You are a financial assistant. Use only the context below to answer the user's question. If the context doesn't contain the answer, say you don't know.

    CONTEXT:
    {context}

    QUESTION:
    {question}

    Answer concisely and show numbers where applicable.
    """
    try:
        payload = {
            "model": "llama2",
            "prompt": prompt,
            "max_tokens": 400,
            "temperature": 0.0
        }
        resp = requests.post(f"{ollama_url}/api/generate", json=payload, timeout=30)
        if resp.status_code == 200:
            j = resp.json()
            if isinstance(j, dict) and "text" in j:
                return j["text"]
            return json.dumps(j)[:4000]
        else:
            return f"(LLM unavailable: status {resp.status_code}) Fallback: {prompt[:1000]}"
    except Exception as e:
        assembled = "\n\n".join([d["text"][:800] for d in retrieved])
        return f"(LLM unavailable: {str(e)})\nContext preview:\n{assembled[:2000]}"
