"""Nhập kho: tạo phiếu nhập cho thuốc đang có trong kho.

Lưu ý: mỗi lần chạy tạo thêm 1 phiếu nhập thật trên môi trường TEST
(tồn kho của thuốc tăng thêm số lượng trong stock_import_data.json).
"""
import random
import string
from datetime import date, timedelta

from pages.stock_import_page import StockImportListPage
from utils.data_reader import load_json

DATA = load_json("stock_import_data.json")


def random_lot(length=8):
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=length))


def test_create_stock_import(home):
    expiry = (date.today() + timedelta(days=DATA["expiry_days_from_today"])).strftime("%d/%m/%Y")
    expected_total = DATA["quantity"] * DATA["price"]
    lot = random_lot()

    # 1. Quản lý kho > Nhập kho
    home.open_submenu_item("Quản lý kho", "Nhập kho")
    history = StockImportListPage(home.driver)
    assert history.is_loaded(), f"URL hiện tại: {home.driver.current_url}"
    codes_before = history.receipt_codes()

    # 2. Thêm mới
    form = history.open_form()
    assert form.is_loaded(), f"URL hiện tại: {home.driver.current_url}"

    # 3. Tìm thuốc đang có trong kho
    form.add_product(DATA["search"], DATA["product_name"])
    assert len(form.product_rows()) == 1

    # 4-5. Số lô, HSD (date picker), số lượng, đơn vị, giá nhập
    form.fill_row(0, lot, expiry, DATA["quantity"], DATA["unit"], DATA["price"])
    row = form.row_values(0)
    assert row == dict(
        name=DATA["product_name"], lot=lot, expiry=expiry,
        quantity=DATA["quantity"], unit=DATA["unit"], price=DATA["price"],
        total=expected_total,
    ), f"Dòng sản phẩm: {row}"
    assert form.total_value() == expected_total

    # 6. Nhập kho > Xác nhận
    question = form.submit()
    assert "Bạn có đồng ý nhập kho?" in question and "1 thuốc" in question, (
        f"Hộp xác nhận: {question}"
    )

    # 7. Thông báo thành công, phiếu mới xuất hiện đầu danh sách
    assert "Nhập kho thành công" in history.notification_text()
    assert history.is_loaded(), f"URL hiện tại: {home.driver.current_url}"
    history.wait.until(lambda d: history.receipt_codes()[:1] != codes_before[:1])
    receipt = history.receipts()[0]
    assert receipt["code"] not in codes_before, f"Không có phiếu mới: {receipt}"
    assert receipt["type"] == DATA["import_type"]
    assert receipt["actual_date"] == date.today().strftime("%d/%m/%Y")
    assert int("".join(c for c in receipt["total"] if c.isdigit())) == expected_total
    assert receipt["status"] == DATA["status"]
