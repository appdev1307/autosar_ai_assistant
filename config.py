import os
from dotenv import load_dotenv

load_dotenv()

# LLM Provider
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "anthropic")  # "anthropic" or "ollama"

# Anthropic
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-opus-4-1-20250805")

# Ollama
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2:1.5b")

# RAG
VECTOR_DB_PATH = "vector.pkl"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"   # sentence-transformers model; ~90 MB, downloaded on first run
RAG_TOP_K = 5

# Supported chipsets (informational)
SUPPORTED_CHIPSETS = ["aurix", "s32k", "rh850", "spc58", "tms570"]
