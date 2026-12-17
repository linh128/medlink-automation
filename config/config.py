import os
from pathlib import Path

from dotenv import load_dotenv

BASE_URL = "https://test-nhathuoc.medlink.vn"
BROWSER = "chrome"
TIMEOUT = 20
TYPE_DELAY = 0.1

# --- Credentials (TEST environment), loaded from .env at project root ---
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

_REQUIRED_ENV_VARS = (
    "MEDLINK_USER_1",
    "MEDLINK_PASS_1",
    "MEDLINK_USER_2",
    "MEDLINK_PASS_2",
)

_missing = [name for name in _REQUIRED_ENV_VARS if not os.getenv(name)]
if _missing:
    raise RuntimeError(
        "Thiếu biến môi trường: " + ", ".join(_missing) + ". "
        "Hãy copy .env.example thành .env ở thư mục gốc project "
        "và điền đủ giá trị cho các biến trên."
    )

MEDLINK_USER_1 = os.getenv("MEDLINK_USER_1")
MEDLINK_PASS_1 = os.getenv("MEDLINK_PASS_1")
MEDLINK_USER_2 = os.getenv("MEDLINK_USER_2")
MEDLINK_PASS_2 = os.getenv("MEDLINK_PASS_2")
