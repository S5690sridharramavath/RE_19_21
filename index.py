# index.py
import json, numpy as np, faiss, pickle
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI()

INDEX_PATH = "data/index.json"
FAISS_PATH = "data/faiss.index"
META_PATH = "data/faiss_meta.pkl"

def page_to_text(page):
    """Combine all extracted fields into one searchable string."""
    parts = [
        page.get("title", ""),
        page.get("description", ""),
        " ".join(page.get("steps", [])),
        " ".join(page.get("figures", [])),
        " ".join(page.get("keywords", [])),
    ]
    return " ".join(p for p in parts if p).strip()

def embed(texts):
    resp = client.embeddings.create(
        model="text-embedding-3-small",
        input=texts
    )
    return np.array([e.embedding for e in resp.data], dtype="float32")

def build_index():
    with open(INDEX_PATH) as f:
        pages = json.load(f)

    # Only index pages that have been analyzed
    valid = [p for p in pages if p.get("description")]
    print(f"Indexing {len(valid)} analyzed pages...")

    texts = [page_to_text(p) for p in valid]
    vectors = embed(texts)

    dim = vectors.shape[1]
    index = faiss.IndexFlatIP(dim)  # inner product = cosine on normalized vecs
    faiss.normalize_L2(vectors)
    index.add(vectors)

    faiss.write_index(index, FAISS_PATH)
    with open(META_PATH, "wb") as f:
        pickle.dump(valid, f)

    print(f"FAISS index saved: {FAISS_PATH}")

def retrieve(query, k=5):
    index = faiss.read_index(FAISS_PATH)
    with open(META_PATH, "rb") as f:
        meta = pickle.load(f)

    q_vec = embed([query])
    faiss.normalize_L2(q_vec)
    scores, ids = index.search(q_vec, k)

    results = []
    for score, idx in zip(scores[0], ids[0]):
        if idx >= 0:
            results.append({"score": float(score), **meta[idx]})
    return results

if __name__ == "__main__":
    build_index()
