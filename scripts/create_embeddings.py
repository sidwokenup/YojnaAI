import json
import faiss
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

# Paths
DATA_DIR = Path("data/processed")
INPUT_FILE = DATA_DIR / "yojna_master_cleaned.json"
INDEX_FILE = DATA_DIR / "faiss_index.bin"
METADATA_FILE = DATA_DIR / "metadata.json"

# Model
MODEL_NAME = "all-MiniLM-L6-v2"

def prepare_text_for_embedding(scheme):
    """
    Converts a scheme dictionary into a single descriptive text block.
    Only includes the most important semantic fields for search.
    """
    scheme_name = scheme.get("scheme_name", "")
    description = scheme.get("description", "")
    
    benefits = scheme.get("benefits", [])
    benefits_str = ", ".join(benefits) if isinstance(benefits, list) else str(benefits)
    
    eligibility = scheme.get("eligibility", [])
    eligibility_str = ", ".join(eligibility) if isinstance(eligibility, list) else str(eligibility)
    
    # Construct the final text
    text = f"""
    Scheme: {scheme_name}
    
    Description:
    {description}
    
    Benefits:
    {benefits_str}
    
    Eligibility:
    {eligibility_str}
    """
    return text.strip()

def main():
    if not INPUT_FILE.exists():
        print(f"❌ Input file not found: {INPUT_FILE}")
        return

    print(f"📥 Loading cleaned dataset from {INPUT_FILE}...")
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        schemes = json.load(f)

    if not schemes:
        print("❌ Dataset is empty!")
        return

    print(f"🧠 Initializing embedding model: {MODEL_NAME}...")
    model = SentenceTransformer(MODEL_NAME, device="cpu")

    print(f"📝 Preparing text chunks for {len(schemes)} schemes...")
    texts = []
    metadata = []
    
    for idx, scheme in enumerate(schemes):
        # Create embedding text
        text = prepare_text_for_embedding(scheme)
        texts.append(text)
        
        # Save metadata (the full original scheme)
        scheme_meta = scheme.copy()
        scheme_meta["_id"] = idx  # Internal ID mapping to FAISS row
        metadata.append(scheme_meta)

    print("🚀 Generating embeddings (this may take a minute)...")
    # Generate embeddings as a numpy array
    embeddings = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
    
    # Normalize embeddings for cosine similarity (optional but good practice for L2)
    faiss.normalize_L2(embeddings)

    print("🗄️ Building FAISS Vector Index...")
    dimension = embeddings.shape[1]
    
    # Using IndexFlatL2 for exact search. (With normalized vectors, L2 behaves like Cosine Similarity)
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    print(f"💾 Saving FAISS index to {INDEX_FILE}...")
    faiss.write_index(index, str(INDEX_FILE))

    print(f"💾 Saving Metadata to {METADATA_FILE}...")
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print("✅ Embedding Phase Complete!")
    print(f"   Total vectors: {index.ntotal}")
    print(f"   Vector dimension: {dimension}")

if __name__ == "__main__":
    main()
