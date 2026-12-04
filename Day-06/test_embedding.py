
from embeddings.embedding_client import (
    generate_embedding,
    generate_embeddings
)

# Example 1: Single text
text = "Python is a programming language"

embedding = generate_embedding(text)

print("Embedding dimensions:", len(embedding))
print("First 10 values:", embedding[:10])


# Example 2: Multiple texts
texts = [
    "Python is a programming language",
    "JavaScript is used for web development",
    "I love building AI agents"
]

embeddings = generate_embeddings(texts)

print("\nNumber of embeddings:", len(embeddings))
print("Dimensions:", len(embeddings[0]))
