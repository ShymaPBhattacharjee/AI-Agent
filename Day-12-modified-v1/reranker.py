
from openai import OpenAI
from dotenv import load_dotenv
import os
import re

# Load configuration
load_dotenv()

# Initialize Groq client
client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)

MODEL = os.getenv("LLM_MODEL")


def rerank(query, candidates, top_k=3):

    scored = []

    for candidate in candidates:

        prompt = f"""
You are a document relevance evaluator.

User Query:
{query}

Document:
{candidate["text"]}

Give a relevance score from 0 to 100.

100 = directly answers the query
0 = completely irrelevant

Return ONLY the numeric score.
"""

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a document relevance evaluator. "
                        "Return only a numeric score."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0
        )

        score_text = (
            response.choices[0].message.content or ""
        ).strip()

        # Extract numeric score
        match = re.search(r"\b\d+(?:\.\d+)?\b", score_text)

        try:
            score = float(match.group()) if match else 0

            # Keep scores within the expected range
            score = max(0, min(100, score))

        except (ValueError, AttributeError):
            score = 0

        # IMPORTANT: Append for every candidate
        scored.append({
            **candidate,
            "rerank_score": score
        })

        print(
            f"Chunk {candidate['chunk_id']} "
            f"| Rerank Score: {score}"
        )

    scored.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return scored[:top_k]
