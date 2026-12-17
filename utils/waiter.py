import time


def wait_until(condition, timeout=15, interval=0.5, message="Điều kiện không thành công"):
    """Gọi condition() lặp lại tới khi trả về giá trị truthy (và trả về giá trị đó),
    quá timeout thì báo lỗi. Dùng cho hiệu ứng bất đồng bộ thay vì sleep cố định."""
    deadline = time.monotonic() + timeout
    last = None
    while True:
        last = condition()
        if last:
            return last
        if time.monotonic() >= deadline:
            raise AssertionError(f"{message} (sau {timeout}s)")
        time.sleep(interval)
