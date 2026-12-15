from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load the model once
embedding_model = SentenceTransformer(MODEL_NAME)


def create_embedding(text: str):
    embedding = embedding_model.encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()

def embed_chunks(chunks):
    embedded_chunks = []
    
    for chunk in chunks:
        embedding = create_embedding(chunk["text"])
        
        embedded_chunks.append({
            "text": chunk["text"],
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"],
            "embedding": embedding
        })
        
    return embedded_chunks