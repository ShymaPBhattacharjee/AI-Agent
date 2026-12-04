
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load the model once
embedding_model = SentenceTransformer(MODEL_NAME)

# Example 1: Single text
text1 = "Python is a programming language."

text2 = "Python is used for software development."

def generate_embedding(text: str):
    return embedding_model.encode(
        text,
        normalize_embeddings=True
    )

embedding1 = generate_embedding(text1)

embedding2 = generate_embedding(text2)

print(len(embedding1))
print(len(embedding2))





