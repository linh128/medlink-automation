"""Tạo hóa đơn bán lẻ cho khách hàng mới.

2 test độc lập:
- test_create_customer_on_invoice: dừng ở bước tạo khách hàng thành công.
- test_create_retail_invoice: đi hết luồng đến khi tạo hóa đơn thành công.

Lưu ý: mỗi lần chạy cả file tạo thêm 2 khách hàng và 1 hóa đơn thật trên TEST
(tồn kho của lô được chọn giảm theo số lượng bán).
"""
import pytest

from pages.invoice_page import InvoiceListPage
from utils.data_reader import load_json
from utils.random_data import random_code, random_phone

DATA = load_json("invoice_data.json")
EXPECTED_TOTAL = DATA["quantity"] * DATA["unit_price"]


@pytest.fixture
def customer():
    return dict(name=DATA["customer_prefix"] + random_code(), phone=random_phone())


def open_retail_form(home):
    """Bước 1: Hoá đơn > Tạo đơn bán lẻ. Trả về (trang danh sách, mã HĐ đang có, form)."""
    home.open_item(None, "Hoá đơn")
    invoices = InvoiceListPage(home.driver)
    assert invoices.is_loaded(), f"URL hiện tại: {home.driver.current_url}"
    codes_before = invoices.invoice_codes()

    form = invoices.open_retail_form()
    assert form.is_loaded(), f"URL hiện tại: {home.driver.current_url}"
    return invoices, codes_before, form


def add_product(form):
    """Bước 2: tìm Panadol, chọn 1 lô còn đủ hàng, đổi 1 Viên thành 2 Vỉ."""
    need = DATA["quantity"] * DATA["viên_per_unit"]
    lot = form.add_product(DATA["search"], DATA["product_name"], min_stock=need)
    assert form.row_values(0)["quantity"] == 1
    form.set_unit(0, DATA["unit"])
    form.set_quantity(0, DATA["quantity"])
    row = form.row_values(0)
    assert row == dict(
        name=DATA["product_name"], lot=lot, unit=DATA["unit"],
        price=DATA["unit_price"], quantity=DATA["quantity"],
    ), f"Dòng sản phẩm: {row}"
    assert form.grand_total() == EXPECTED_TOTAL


def create_customer(form, customer):
    """Bước 3-4: nút + cạnh ô khách hàng > nhập tên, SĐT > Thêm mới > Đồng ý."""
    modal = form.open_add_customer()
    assert modal.is_open(), "Không mở được popup 'Thêm khách hàng mới'"
    question = modal.create(customer["name"], customer["phone"])
    assert "thêm mới khách hàng" in question, f"Hộp xác nhận: {question}"
    message = form.wait_notification("Thêm khách hàng mới thành công")
    assert "Thêm khách hàng mới thành công" in message, f"Thông báo: {message}"
    form.close_notifications()
    form.wait.until(lambda d: form.customer_name() == customer["name"])


def test_create_customer_on_invoice(home, customer):
    _, _, form = open_retail_form(home)
    add_product(form)
    create_customer(form, customer)


def test_create_retail_invoice(home, customer):
    invoices, codes_before, form = open_retail_form(home)
    add_product(form)
    create_customer(form, customer)

    # 5. Tạo mới > Đồng ý
    question = form.submit()
    assert "hoàn thành đơn" in question, f"Hộp xác nhận: {question}"

    # 6. Thông báo thành công, hóa đơn mới ở đầu danh sách
    message = invoices.wait_notification("Tạo hóa đơn thành công")
    assert "Tạo hóa đơn thành công" in message, f"Thông báo: {message}"
    assert invoices.is_loaded(), f"URL hiện tại: {home.driver.current_url}"
    invoices.wait.until(lambda d: invoices.invoice_codes()[:1] != codes_before[:1])
    invoice = invoices.invoices()[0]
    assert invoice["code"] not in codes_before, f"Không có hóa đơn mới: {invoice}"
    assert invoice["customer_code"].startswith("CUS"), f"Hóa đơn: {invoice}"
    assert invoice["customer"] == customer["name"]
    assert invoice["phone"] == customer["phone"]
    assert invoice["payment"] == DATA["payment"]
    assert int("".join(c for c in invoice["total"] if c.isdigit())) == EXPECTED_TOTAL
    assert invoice["type"] == DATA["invoice_type"]
    assert invoice["status"] == DATA["status"]
