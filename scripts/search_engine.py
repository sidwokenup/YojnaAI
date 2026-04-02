import json
import faiss
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
import time

# Paths
DATA_DIR = Path("data/processed")
INDEX_FILE = DATA_DIR / "faiss_index.bin"
METADATA_FILE = DATA_DIR / "metadata.json"

# Model (Must match the one used for creation)
MODEL_NAME = "all-MiniLM-L6-v2"

class SchemeSearchEngine:
    def __init__(self):
        print(f"Loading Model: {MODEL_NAME}...")
        self.model = SentenceTransformer(MODEL_NAME, device="cpu")
        
        print(f"Loading FAISS Index from {INDEX_FILE}...")
        self.index = faiss.read_index(str(INDEX_FILE))
        
        print(f"Loading Metadata from {METADATA_FILE}...")
        with open(METADATA_FILE, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)
            
        print("✅ Search Engine Ready!\n")

    def search(self, query: str, top_k: int = 5):
        """
        Searches for the most relevant schemes based on the query.
        Returns a list of dictionaries containing scheme data and similarity score.
        """
        start_time = time.time()
        
        # 1. Convert query to embedding
        query_vector = self.model.encode([query], convert_to_numpy=True)
        faiss.normalize_L2(query_vector)
        
        # 2. Search FAISS index
        # D is distances (lower is closer for L2, but since vectors are normalized, 
        # L2 distance is related to cosine similarity: L2^2 = 2 - 2*CosineSimilarity)
        # I is indices of the metadata
        D, I = self.index.search(query_vector, top_k)
        
        results = []
        for i, idx in enumerate(I[0]):
            if idx == -1: # FAISS returns -1 if not enough results
                continue
                
            # Convert L2 distance to an intuitive similarity score (0 to 1)
            # For normalized vectors: cosine_sim = 1 - (L2_dist^2 / 2)
            l2_dist_sq = D[0][i]
            cosine_sim = 1.0 - (l2_dist_sq / 2.0)
            
            scheme_data = self.metadata[idx]
            results.append({
                "score": round(float(cosine_sim), 4),
                "scheme_name": scheme_data.get("scheme_name", "Unknown"),
                "description": scheme_data.get("description", "")[:200] + "...", # Truncate for display
                "url": scheme_data.get("url", "")
            })
            
        elapsed_time = time.time() - start_time
        return results, elapsed_time

def main():
    if not INDEX_FILE.exists() or not METADATA_FILE.exists():
        print("❌ Error: Index or metadata file not found. Run create_embeddings.py first.")
        return

    engine = SchemeSearchEngine()
    
    test_queries = [
        "scholarship for students",
        "loan for small business",
        "startup funding scheme"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        print("-" * 50)
        
        results, time_taken = engine.search(query, top_k=3)
        
        for i, res in enumerate(results):
            print(f"{i+1}. [{res['score']}] {res['scheme_name']}")
            print(f"   URL: {res['url']}")
            print(f"   Desc: {res['description']}\n")
            
        print(f"⏱️  Search took {time_taken:.3f} seconds")

if __name__ == "__main__":
    main()
