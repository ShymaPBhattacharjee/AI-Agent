
import json
import sqlite3
import numpy as np

from sentence_transformers import SentenceTransformer


# ==========================================
# Configuration
# ==========================================

DATABASE = "memory.db"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


# ==========================================
# Load Embedding Model
# ==========================================

print("Loading embedding model...")

embedding_model = SentenceTransformer(MODEL_NAME)

print("Embedding model loaded successfully!")


# ==========================================
# Create Database
# ==========================================

def create_database():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT,
            assistant_message TEXT,
            embedding TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


# ==========================================
# Generate Embedding
# ==========================================

def create_embedding(text):

    embedding = embedding_model.encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()


# ==========================================
# Cosine Similarity
# ==========================================

def cosine_similarity(vector1, vector2):

    v1 = np.array(vector1)
    v2 = np.array(vector2)

    denominator = np.linalg.norm(v1) * np.linalg.norm(v2)

    if denominator == 0:
        return 0.0

    return float(np.dot(v1, v2) / denominator)


# ==========================================
# Save Memory
# ==========================================

def save_memory(user_message, assistant_message):

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    # Check for exact duplicate
    cursor.execute(
        """
        SELECT id
        FROM memories
        WHERE user_message = ?
        AND assistant_message = ?
        LIMIT 1
        """,
        (user_message, assistant_message)
    )

    existing_memory = cursor.fetchone()

    if existing_memory:

        print("Duplicate memory detected. Skipping insertion.")

        connection.close()

        return

    # Generate embedding
    text = user_message + "\n" + assistant_message

    embedding = create_embedding(text)

    # Insert new memory
    cursor.execute(
        """
        INSERT INTO memories (
            user_message,
            assistant_message,
            embedding
        )
        VALUES (?, ?, ?)
        """,
        (
            user_message,
            assistant_message,
            json.dumps(embedding)
        )
    )

    connection.commit()
    connection.close()

    print("Memory saved successfully!")


# ==========================================
# Search Semantic Memories
# ==========================================

def search_semantic_memories(query, top_k=3, threshold=0.50):

    query_embedding = create_embedding(query)

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            user_message,
            assistant_message,
            embedding,
            created_at
        FROM memories
    """)

    rows = cursor.fetchall()

    connection.close()

    results = []

    for (
        user_message,
        assistant_message,
        embedding_json,
        created_at
    ) in rows:

        memory_embedding = json.loads(embedding_json)

        score = cosine_similarity(
            query_embedding,
            memory_embedding
        )

        print(
            f"Similarity with '{user_message}': {score:.4f}"
        )

        if score >= threshold:

            results.append({
                "user_message": user_message,
                "assistant_message": assistant_message,
                "created_at": created_at,
                "score": score
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


# ==========================================
# Remove Exact Duplicate Memories
# ==========================================

def remove_duplicate_memories():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM memories
        WHERE id NOT IN (
            SELECT MIN(id)
            FROM memories
            GROUP BY user_message, assistant_message
        )
    """)

    deleted_count = cursor.rowcount

    connection.commit()
    connection.close()

    print(f"Deleted {deleted_count} duplicate memories.")


# ==========================================
# View Total Memories
# ==========================================

def get_memory_count():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM memories")

    count = cursor.fetchone()[0]

    connection.close()

    return count


def save_semantic_memory(fact):
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    embedding = create_embedding(fact)

    cursor.execute(
        """
        INSERT INTO memories
        (
            user_message,
            assistant_message,
            embedding
        )
        VALUES (?, ?, ?)
        """,
        (
            fact,
            "",
            json.dumps(embedding)
        )
    )

    connection.commit()
    connection.close()


# ==========================================
# Initialize Database
# ==========================================

if __name__ == "__main__":

    create_database()

    print("Memory database initialized!")

    print("Total memories:", get_memory_count())
