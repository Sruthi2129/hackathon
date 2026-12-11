import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
MOCK_DATA_DIR = BASE_DIR / "mock_data"

load_dotenv(BASE_DIR / ".env")

DEFAULT_USE_MOCK_DATA = os.getenv("USE_MOCK_DATA", "true").lower() == "true"
MEMBER2_API_URL = os.getenv("MEMBER2_API_URL", "http://localhost:8001").rstrip("/")
MEMBER3_API_URL = os.getenv("MEMBER3_API_URL", "http://localhost:8002").rstrip("/")
API_TIMEOUT_SECONDS = int(os.getenv("API_TIMEOUT_SECONDS", "15"))
