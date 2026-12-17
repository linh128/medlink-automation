import warnings

import requests

from config.config import API_BASE_URL, API_TIMEOUT, check_api_host

# Chỉ GET mới được thử lại, và chỉ khi lỗi kết nối (request chưa tới server).
GET_RETRIES = 2


class BaseClient:
    """Gửi request và trả về Response; không assert, không đọc body. Không dùng Session để
    mỗi request độc lập (không mang cookie / trạng thái giữa các test)."""

    def __init__(self, token=None, base_url=API_BASE_URL, timeout=API_TIMEOUT):
        self.base_url = check_api_host(base_url).rstrip("/")
        self._token = token
        self.timeout = timeout

    def __repr__(self):
        # không để token lọt vào log / thông báo assert của pytest
        return f"{type(self).__name__}(base_url={self.base_url!r}, token={'***' if self._token else None})"

    def request(self, method, path, *, retry=True, **kwargs):
        """retry=False cho các GET có tác dụng ghi (vd xoá / huỷ), để không gọi lặp."""
        method = method.upper()
        headers = {"Accept": "application/json", **kwargs.pop("headers", {})}
        if self._token and "Authorization" not in headers:
            headers["Authorization"] = f"Bearer {self._token}"
        kwargs.setdefault("timeout", self.timeout)
        url = self.base_url + path

        attempts = 1 + (GET_RETRIES if method == "GET" and retry else 0)
        for attempt in range(1, attempts + 1):
            try:
                return requests.request(method, url, headers=headers, **kwargs)
            except requests.exceptions.ConnectionError:
                if attempt == attempts:
                    raise
                warnings.warn(f"GET {path}: lỗi kết nối, thử lại lần {attempt}/{GET_RETRIES}")

    def get(self, path, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self.request("POST", path, **kwargs)

    def put(self, path, **kwargs):
        return self.request("PUT", path, **kwargs)

    def delete(self, path, **kwargs):
        return self.request("DELETE", path, **kwargs)
