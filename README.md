# medlink-automation

Bộ test tự động cho web Medlink Nhà thuốc, **chỉ chạy trên môi trường TEST**: https://test-nhathuoc.medlink.vn

- **UI** (Selenium + pytest): 19 test — đăng nhập, trang chủ, menu, sản phẩm, nhập kho, hoá đơn.
- **API** (requests + jsonschema): 30 test — auth, sản phẩm, nhập kho, hoá đơn.

## Yêu cầu

- Python 3.13
- Google Chrome (bản mới). Selenium tự tải ChromeDriver phù hợp, không cần cài riêng.
- Một tài khoản đăng nhập môi trường TEST, và client ID / secret OAuth2 cho test API — xin người quản lý repo.
- Tuỳ chọn, chỉ để xem báo cáo Allure trên máy: Node.js và Java.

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
MEDLINK_USER=            # tài khoản đăng nhập TEST (dùng cho cả UI và API)
MEDLINK_PASS=
MEDLINK_CLIENT_ID=       # chỉ cần cho test API
MEDLINK_CLIENT_SECRET=
```

- Thiếu `MEDLINK_USER` / `MEDLINK_PASS`, pytest sẽ dừng ngay và báo tên biến thiếu.
- Thiếu `MEDLINK_CLIENT_ID` / `MEDLINK_CLIENT_SECRET`, test API được **skip**, test UI vẫn chạy bình thường.
- `.env` đã nằm trong `.gitignore` — **tuyệt đối không commit file này**, không dán tài khoản vào code, issue hay chat.
- Biến môi trường đã đặt sẵn trên máy (ví dụ trên CI) được ưu tiên hơn giá trị trong `.env`.

Các thông số khác (URL, trình duyệt, timeout) nằm trong [config/config.py](config/config.py).

## Chạy test

Chạy từ thư mục gốc của repo, sau khi đã kích hoạt venv.

```bash
# Theo loại
pytest                                # cả UI và API (UI mở cửa sổ Chrome để xem)
pytest --headless                     # cả UI và API (UI chạy ẩn)
pytest -m "not api" --headless        # chỉ UI (UI chạy ẩn)
pytest -m "not api"                   # chỉ UI, mở cửa sổ Chrome để xem
pytest -m api                         # chỉ API, không mở trình duyệt

Sau mỗi lần chạy:

- Báo cáo HTML ở `reports/report.html` (mở bằng trình duyệt), dữ liệu Allure ở `allure-results/` — xem mục [Báo cáo test](#báo-cáo-test-html--allure).
- Test UI fail thì ảnh chụp màn hình được lưu ở `screenshots/<tên test>.png` và đính kèm vào báo cáo.

Lưu ý: test UI nhập kho và hoá đơn tạo dữ liệu thật trên TEST mỗi lần chạy (chỉ cancel, không xóa). Test API tự dọn dữ liệu `QA-…` mà nó tạo ra.

## Cấu trúc thư mục

```
config/config.py   URL, trình duyệt, timeout, API_BASE_URL, đọc tài khoản từ .env
conftest.py        fixture driver (mở/đóng Chrome), fixture home (đăng nhập sẵn + đóng popup), chụp màn hình khi fail (đính kèm vào báo cáo)
pages/             Page Object: locator và thao tác cho từng trang
tests/             các file test UI
tests/api/         các file test API (test_api_*.py)
api/               client gọi API (auth, sản phẩm, nhập kho, hoá đơn)
schemas/           JSON schema để kiểm tra response API
data/              dữ liệu test dạng JSON (case login sai, danh sách menu...)
utils/             hàm dùng chung (đọc JSON, dữ liệu giả cho API, wait_until, kiểm tra schema)
```

Thêm test mới:

- Locator và thao tác trên trang → viết trong `pages/`, không viết thẳng trong test.
- Test cần đăng nhập sẵn → dùng fixture `home` thay vì tự login.
- Nhiều case giống nhau → đưa dữ liệu vào `data/*.json` và dùng `pytest.mark.parametrize`.
- Dữ liệu trong `data/` chỉ dùng tài khoản/mật khẩu **giả**.

## API tests

Bộ test API (requests + jsonschema) nằm chung repo, chạy trên **backend của môi trường TEST** (`API_BASE_URL` trong [config/config.py](config/config.py), ghi đè được bằng biến môi trường). Có chốt an toàn: host production bị chặn; host khác chỉ chạy khi có chữ `test` hoặc nằm trong `API_ALLOWED_HOSTS`.

Cần thêm 2 biến trong `.env` (ngoài `MEDLINK_USER` / `MEDLINK_PASS`):

```ini
MEDLINK_CLIENT_ID=
MEDLINK_CLIENT_SECRET=
```

Thiếu 2 biến này thì test API được **skip** (test UI không bị ảnh hưởng). Lệnh chạy xem mục [Chạy test](#chạy-test).

Cấu trúc:

```
api/          client cho từng nhóm API (chỉ gửi request, trả Response; test lo assert)
schemas/      JSON schema của response (chỉ kiểu và cấu trúc, không có dữ liệu thật)
tests/api/    test_api_*.py, conftest.py (token, cleanup, factory tạo dữ liệu)
utils/        schema_validator.py, waiter.py (wait_until), api_data_factory.py (dựng payload)
```

Quy ước dữ liệu:

- Mọi dữ liệu test tạo ra có mã/tên dạng `QA-<8 ký tự>` (lô hàng dạng `QA` + 6 ký tự).
- Mỗi test tự tạo dữ liệu qua factory và tự dọn sau khi chạy (kể cả khi fail), theo thứ tự ngược: xoá hoá đơn → huỷ phiếu nhập → xoá sản phẩm. Phiếu nhập đã huỷ và hoá đơn đã xoá vẫn còn bản ghi với `status = 0` (API không xoá hẳn).
- Bug server đã biết đánh dấu `xfail(strict=True, raises=KnownBug)`: khi server sửa xong, test sẽ báo XPASS để gỡ marker.

## Báo cáo test (HTML + Allure)

Mỗi lần chạy `pytest` tự sinh 2 loại báo cáo (cấu hình trong [pytest.ini](pytest.ini)):

- **HTML**: `reports/report.html`, 1 file duy nhất, mở thẳng bằng trình duyệt.
- **Allure**: dữ liệu thô ở `allure-results/` (bị xoá và ghi lại mỗi lần chạy). Test chia 2 nhóm **UI** / **API** ở tab *Suites*.

Test UI fail thì ảnh chụp màn hình được đính kèm vào cả 2 báo cáo.

Xem báo cáo Allure (cần Node.js và Java):

```bash
npx allure-commandline serve allure-results                                   # dựng và mở ngay trên trình duyệt
npx allure-commandline generate --single-file allure-results -o allure-report --clean   # tạo allure-report/index.html
```

Các thư mục `reports/`, `allure-results/`, `allure-report/` không đưa vào git.

## CI (GitHub Actions)

Workflow [.github/workflows/tests.yml](.github/workflows/tests.yml) chạy khi push lên `main`, khi mở pull request, hoặc bấm tay trong tab **Actions**:

1. **check** — cài thư viện, kiểm tra cú pháp và `pytest --collect-only`. Bắt lỗi import, thụt lề... mà không cần tài khoản.
2. **ui-tests** — chạy test UI (`pytest -m "not api" --headless`) với Chrome headless. Nếu fail, ảnh chụp màn hình được đính kèm ở mục *Artifacts* của lần chạy.
3. **api-tests** — chạy test API (`pytest -m api`), không mở trình duyệt.

Mỗi job test đều upload artifact `ui-test-reports` / `api-test-reports` (kể cả khi fail), gồm `reports/report.html` và `allure-report/index.html`. Tải về, giải nén rồi mở 2 file đó bằng trình duyệt.

Thiết lập một lần cho repo: **Settings → Secrets and variables → Actions → New repository secret**, tạo các secret `MEDLINK_USER`, `MEDLINK_PASS`, `MEDLINK_CLIENT_ID`, `MEDLINK_CLIENT_SECRET` (thiếu 2 secret cuối thì test API bị skip).

Lưu ý: job **ui-tests** gọi thẳng vào server TEST. Nếu server TEST đang lỗi (502) hoặc tải chậm, test có thể fail dù code không sai — xem log/ảnh chụp rồi bấm **Re-run jobs**.
