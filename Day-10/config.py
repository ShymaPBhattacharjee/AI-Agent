
import os
from pathlib import Path

from dotenv import load_dotenv, find_dotenv
from openai import OpenAI


# Locate .env from the current working directory.
# find_dotenv searches parent directories as well.
env_path = find_dotenv(usecwd=True)

# Fallback: .env one directory above this file.
if not env_path:
    fallback_path = Path(__file__).resolve().parent.parent / ".env"
    if fallback_path.exists():
        env_path = str(fallback_path)

if env_path:
    load_dotenv(env_path)
else:
    load_dotenv()


LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL")


# Validate configuration
if not LLM_API_KEY:
    raise ValueError(
        "LLM_API_KEY is missing. Check your .env file."
    )

if not LLM_MODEL:
    raise ValueError(
        "LLM_MODEL is missing. Check your .env file."
    )

if not LLM_BASE_URL:
    raise ValueError(
        "LLM_BASE_URL is missing. Check your .env file."
    )


# Create one shared LLM client
llm_client = OpenAI(
    base_url=LLM_BASE_URL,
    api_key=LLM_API_KEY,
    timeout=60.0,
    max_retries=2
)
