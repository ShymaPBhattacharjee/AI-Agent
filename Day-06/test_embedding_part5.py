
from sentence_transformers import SentenceTransformer
from similarity import cosine_similarity

# Load embedding model once
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

embedding_model = SentenceTransformer(MODEL_NAME)


def create_embedding(content: str):
    embedding = embedding_model.encode(
        content,
        normalize_embeddings=True
    )

    return embedding.tolist()
