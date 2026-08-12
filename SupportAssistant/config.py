import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "docs"
CHROMA_DIR = BASE_DIR / "chroma_db"

EMBEDDING_MODEL = 'all-MiniLM-L6-v2'
CHROMA_COLLECTION_NAME = "zepto_policies"

TOP_K = 3
MOCK_SNIPPET_LENGTH = 200

MOCK_LLM = os.getenv("MOCK_LLM", "1") == "1"

GROQ_API_KEY = os.getenv('GROQ_API_KEY')
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    'llama-3.3-8b-instant'
)

API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "7860"))

POLICY_KEYWORDS = (
    "delivery", "return",
    "refund", "membership",
    "tracking", "cancel",
    "gift card", "support hours",
)

GENERAL_MOCK_RESPONSE = (
    "I can only answer questions about Zepto policies right now."
)

DEFAULT_CONFIDENCE = 1.0
MAX_LLM_RETRIES = 2