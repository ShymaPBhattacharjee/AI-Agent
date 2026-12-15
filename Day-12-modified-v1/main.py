
from pathlib import Path

from advanced_rag import build_rag, retrieve
from generator import generate_answer


DOCUMENT_PATH = (
    Path("documents") / "python.txt"
)


def main():

    if not DOCUMENT_PATH.exists():
        print(f"Document not found: {DOCUMENT_PATH}")
        return

    text = DOCUMENT_PATH.read_text(
        encoding="utf-8"
    )

    print("Building RAG knowledge base ...")

    chunks = build_rag(
        text,
        DOCUMENT_PATH.name
    )

    print(f"Total chunks created: {len(chunks)}")

    print("Advanced RAG is ready!")

    while True:

        query = input("\nYou: ").strip()

        if query.lower() in {"exit", "quit"}:
            break

        if not query:
            continue

        results = retrieve(
            query,
            top_k=5
        )

        if not results:
            print("\nNo relevant documents retrieved.")
            continue

        print("\nRetrieved Sources:")

        for result in results:

            print(
                f"- {result['source']} "
                f"(chunk {result['chunk_id']}) "
                f"| Score: {result['rerank_score']}"
            )

        answer = generate_answer(
            query,
            results
        )

        print("\nRAG:")
        print(answer)


if __name__ == "__main__":
    main()
