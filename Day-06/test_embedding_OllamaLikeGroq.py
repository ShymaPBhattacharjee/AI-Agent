
from sentence_transformers import SentenceTransformer
from similarity import cosine_similarity



MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load the model once
embedding_model = SentenceTransformer(MODEL_NAME)

# Example 1: Single text
sentence1 = "Python is a programming language."

sentence2 = "Python is used for software development."

def generate_embedding(text: str):
    return embedding_model.encode(
        text,
        normalize_embeddings=True
    )

embedding1 = generate_embedding(sentence1)

embedding2 = generate_embedding(sentence2)

# print(len(embedding1))
# print(len(embedding2))

score = cosine_similarity(
    embedding1,
    embedding2
)

print(score)





