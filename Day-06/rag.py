
from openai import OpenAI
from dotenv import load_dotenv
import os

from retriever import load_documents
from test_embedding_part5 import create_embedding
from similarity import cosine_similarity

# Load environment configuration
load_dotenv()

# Initialize Groq client
client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)

MODEL = os.getenv("LLM_MODEL")

# Load documents
documents = load_documents()

# Generate document embeddings
document_embeddings = {}

for filename, content in documents.items():
    document_embeddings[filename] = create_embedding(content)

print("=" * 40)
print("       My AI Assistant")
print("=" * 40)

while True:

    user_input = input("\nYou : ").strip()

    if user_input.lower() in ["quit", "exit"]:
        print("\nAI  : Goodbye! Have a great day.")
        break

    if not user_input:
        continue

    try:
        # Generate question embedding
        question_embedding = create_embedding(user_input)

        best_score = -1
        best_document = None

        # Find the most relevant document
        for filename, embedding in document_embeddings.items():

            score = cosine_similarity(
                question_embedding,
                embedding
            )

            if score > best_score:
                best_score = score
                best_document = filename

        if best_document is None:
            print("\nAI : No documents available.")
            continue

        # Retrieve relevant context
        context = documents[best_document]

        prompt = f"""
Answer the question using only the following information.

If the answer is not available in the context,
say that you don't know based on the provided documents.

Context:
{context}

Question:
{user_input}
"""

        # Generate response using Groq
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_completion_tokens=2048
        )

        print("\nAI :", response.choices[0].message.content)

        print(f"\n[Retrieved: {best_document}]")
        print(f"[Similarity Score: {best_score:.4f}]")

    except Exception as e:
        print("\nError:", str(e))
