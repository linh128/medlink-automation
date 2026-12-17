import os
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

BASE_URL = "https://test-nhathuoc.medlink.vn"
BROWSER = "chrome"
TIMEOUT = 20
TYPE_DELAY = 0.1

# --- Credentials (TEST environment), loaded from .env at project root ---
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

_REQUIRED_ENV_VARS = (
    "MEDLINK_USER",
    "MEDLINK_PASS",
)

_missing = [name for name in _REQUIRED_ENV_VARS if not os.getenv(name)]
if _missing:
    raise RuntimeError(
        "Thiếu biến môi trường: " + ", ".join(_missing) + ". "
        "Hãy copy .env.example thành .env ở thư mục gốc project "
        "và điền đủ giá trị cho các biến trên."
    )

MEDLINK_USER = os.getenv("MEDLINK_USER")
MEDLINK_PASS = os.getenv("MEDLINK_PASS")

# --- API (cùng môi trường TEST, dùng chung MEDLINK_USER / MEDLINK_PASS) ---
# Backend mà trang UI TEST gọi tới; không phải bí mật, ghi đè được bằng biến môi trường.
API_BASE_URL = os.getenv("API_BASE_URL", "https://medlink-apiv2.ecomedic.vn").rstrip("/")
API_TIMEOUT = float(os.getenv("API_TIMEOUT", "20"))

# Client OAuth2 cho /oauth/token (Basic auth). Không bắt buộc ở đây để test UI và job
# kiểm tra cú pháp vẫn chạy được; thiếu thì test API tự skip.
MEDLINK_CLIENT_ID = os.getenv("MEDLINK_CLIENT_ID", "")
MEDLINK_CLIENT_SECRET = os.getenv("MEDLINK_CLIENT_SECRET", "")

# Chốt an toàn: host production luôn bị chặn; host khác chỉ được chạy khi có chữ "test"
# hoặc nằm trong danh sách cho phép (backend TEST hiện tại không có chữ "test" trong tên).
API_BLOCKED_HOSTS = ("api.medlink.vn",)
API_ALLOWED_HOSTS = tuple(
    h.strip().lower()
    for h in os.getenv("API_ALLOWED_HOSTS", "medlink-apiv2.ecomedic.vn").split(",")
    if h.strip()
)


def check_api_host(url):
    """Từ chối URL không phải môi trường TEST. Chỉ phân tích chuỗi, không gọi mạng."""
    host = (urlparse(url).hostname or "").lower()
    if not host or host in API_BLOCKED_HOSTS:
        raise RuntimeError(f"API_BASE_URL trỏ tới host bị chặn hoặc không hợp lệ: '{host}'")
    if "test" not in host and host not in API_ALLOWED_HOSTS:
        raise RuntimeError(
            f"API_BASE_URL host '{host}' không có chữ 'test' và không nằm trong API_ALLOWED_HOSTS"
        )
    return url


check_api_host(API_BASE_URL)

