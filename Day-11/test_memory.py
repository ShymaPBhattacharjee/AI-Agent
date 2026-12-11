
from memory import (
    create_database,
    save_memory,
    search_semantic_memories,
    remove_duplicate_memories,
    get_memory_count
)


# Initialize database
create_database()


# Save memories
save_memory(
    "My name is Pankaj.",
    "Nice to meet you, Pankaj."
)

save_memory(
    "I am learning Python.",
    "Python is useful for AI development."
)

save_memory(
    "I am learning about MCP.",
    "MCP allows AI applications to use tools."
)


# Remove existing duplicates
remove_duplicate_memories()


# Display total memories
print("\nTotal Memories:", get_memory_count())


# Search memories
results = search_semantic_memories(
    "What is my name",
    top_k=3,
    threshold=0.50
)


print("\nRelevant Memories")
print("-----------------")


for result in results:

    print("\nScore:", round(result["score"], 4))

    print("User:", result["user_message"])

    print("Assistant:", result["assistant_message"])
