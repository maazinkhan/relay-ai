from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_BASE_PATH = BACKEND_ROOT / "knowledge_base"
CHROMA_DB_PATH = BACKEND_ROOT / "chroma_db"

COLLECTION_NAME = "cloudpulse_policies"

