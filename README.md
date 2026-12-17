# medlink-automation

Bộ test UI tự động (Selenium + pytest) cho web Medlink Nhà thuốc, **chỉ chạy trên môi trường TEST**: https://test-nhathuoc.medlink.vn

## Yêu cầu

- Python 3.13
- Google Chrome (bản mới). Selenium tự tải ChromeDriver phù hợp, không cần cài riêng.
- Một tài khoản đăng nhập môi trường TEST — xin người quản lý repo.

## Cài đặt

```bash
git clone https://github.com/linh128/medlink-automation.git
cd medlink-automation

python -m venv venv
```

Kích hoạt môi trường ảo:

| Hệ điều hành | Lệnh |
|---|---|
| Windows (PowerShell) | `venv\Scripts\Activate.ps1` |
| Windows (cmd) | `venv\Scripts\activate.bat` |
| macOS / Linux | `source venv/bin/activate` |

> PowerShell báo lỗi "running scripts is disabled"? Chạy một lần:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

Cài thư viện:

```bash
pip install -r requirements.txt
```

## Cấu hình tài khoản (.env)

Tài khoản **không** nằm trong code. Copy file mẫu rồi điền giá trị:

```bash
# macOS / Linux
cp .env.example .env
# Windows PowerShell
Copy-Item .env.example .env
```

```ini
MEDLINK_USER=
MEDLINK_PASS=
```

- Thiếu biến nào, pytest sẽ dừng ngay và báo tên biến thiếu.
- `.env` đã nằm trong `.gitignore` — **tuyệt đối không commit file này**, không dán tài khoản vào code, issue hay chat.
- Biến môi trường đã đặt sẵn trên máy (ví dụ trên CI) được ưu tiên hơn giá trị trong `.env`.

Các thông số khác (URL, trình duyệt, timeout) nằm trong [config/config.py](config/config.py).

## Chạy test

```bash
pytest                                # chạy tất cả, mở cửa sổ Chrome
pytest --headless                     # chạy ẩn, không mở cửa sổ
pytest tests/test_login.py            # một file
pytest tests/test_login.py::test_login_success   # một test
pytest -k menu                        # các test có tên chứa "menu"
pytest --collect-only -q              # chỉ kiểm tra test load được, không mở trình duyệt
```

Khi một test fail, ảnh chụp màn hình được lưu ở `screenshots/<tên test>.png`.

## Cấu trúc thư mục

```
config/config.py   URL, trình duyệt, timeout, đọc tài khoản từ .env
conftest.py        fixture driver (mở/đóng Chrome), fixture home (đăng nhập sẵn + đóng popup), chụp màn hình khi fail
pages/             Page Object: locator và thao tác cho từng trang
tests/             các file test
data/              dữ liệu test dạng JSON (case login sai, danh sách menu...)
utils/             hàm dùng chung (đọc JSON)
```

Thêm test mới:

- Locator và thao tác trên trang → viết trong `pages/`, không viết thẳng trong test.
- Test cần đăng nhập sẵn → dùng fixture `home` thay vì tự login.
- Nhiều case giống nhau → đưa dữ liệu vào `data/*.json` và dùng `pytest.mark.parametrize`.
- Dữ liệu trong `data/` chỉ dùng tài khoản/mật khẩu **giả**.

## CI (GitHub Actions)

Workflow [.github/workflows/tests.yml](.github/workflows/tests.yml) chạy khi push lên `main`, khi mở pull request, hoặc bấm tay trong tab **Actions**:

1. **check** — cài thư viện, kiểm tra cú pháp và `pytest --collect-only`. Bắt lỗi import, thụt lề... mà không cần tài khoản.
2. **ui-tests** — chạy toàn bộ test với Chrome headless. Nếu fail, ảnh chụp màn hình được đính kèm ở mục *Artifacts* của lần chạy.

Thiết lập một lần cho repo: **Settings → Secrets and variables → Actions → New repository secret**, tạo 2 secret `MEDLINK_USER` và `MEDLINK_PASS`.

Lưu ý: job **ui-tests** gọi thẳng vào server TEST. Nếu server TEST đang lỗi (502) hoặc tải chậm, test có thể fail dù code không sai — xem log/ảnh chụp rồi bấm **Re-run jobs**.
