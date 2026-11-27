
import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# Project paths
BASE_DIR = Path(__file__).resolve().parent
CHUNKS_FILE = BASE_DIR / "chunks.json"
INDEX_FILE = BASE_DIR / "faiss_index.bin"
METADATA_FILE = BASE_DIR / "vector_metadata.json"

# Load extracted agricultural knowledge
with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

chunks = data["chunks"]

if not chunks:
    raise ValueError("No text chunks found!")

texts = [chunk["text"] for chunk in chunks]

print("Loading embedding model...")

# Lightweight sentence embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

print("Generating embeddings...")

embeddings = model.encode(
    texts,
    convert_to_numpy=True,
    normalize_embeddings=True,
    show_progress_bar=True
)

embeddings = np.asarray(embeddings, dtype="float32")

# Create FAISS index
dimension = embeddings.shape[1]

index = faiss.IndexFlatIP(dimension)
index.add(embeddings)

# Save vector database
faiss.write_index(index, str(INDEX_FILE))

# Save associated metadata
metadata = {
    "model": "all-MiniLM-L6-v2",
    "total_vectors": len(chunks),
    "dimension": dimension,
    "chunks": chunks
}

with open(METADATA_FILE, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=2, ensure_ascii=False)

print("\nVECTOR DATABASE CREATED!")
print("Total vectors:", index.ntotal)
print("Embedding dimensions:", dimension)
print("Saved:", INDEX_FILE)
