
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)

MODEL = os.getenv("LLM_MODEL")


def generate_answer(query, results):

    if not results:
        return "The information is not available in the provided context."

    context = "\n\n".join(
        result["text"]
        for result in results
    )

    prompt = f"""
You are a strict Retrieval-Augmented Generation assistant.

Your task is to answer questions using ONLY the
information explicitly available in the provided context.

CONTEXT:
{context}

USER QUESTION:
{query}

STRICT RULES:

1. Use ONLY facts explicitly stated in the context.

2. Do not use your pretrained knowledge, general knowledge,
   assumptions, or external information.

3. Do not add explanations, comparisons, examples,
   advantages, disadvantages, or technical details
   unless they are explicitly mentioned in the context.

4. Do not infer information that is not directly supported
   by the context.

5. If the context contains only partial information,
   provide only that information.

6. Clearly mention which parts of the question cannot
   be answered using the provided context.

7. If no relevant information is available, respond:
   "The information is not available in the provided context."

8. Keep the answer concise and factual.

Remember:
An answer that is factually correct according to general
knowledge is still incorrect if that information is not
present in the provided context.

ANSWER:
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a strict context-grounded RAG assistant. "
                    "Never introduce facts that are not supported "
                    "by the supplied context."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    return (
        response
        .choices[0]
        .message
        .content
        .strip()
    )
