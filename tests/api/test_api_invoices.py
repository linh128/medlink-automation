"""Hoá đơn bán lẻ (khách vãng lai): tạo, đọc lại, trừ tồn, xoá."""
import pytest

from api.exceptions import KnownBug, raise_if_known_bug
from api.invoices_client import InvoicesClient
from tests.api.helpers import find_stock_row
from utils import api_data_factory as factory
from utils.schema_validator import validate_schema
from utils.waiter import wait_until

UNKNOWN_ID = 987654321
STOCK = 24


@pytest.fixture
def stocked_product(product_factory, receipt_factory, inventory):
    """Sản phẩm QA đã nhập 24 viên; trả (sản phẩm, lô)."""
    product = product_factory()
    receipt = receipt_factory(product, quantity=STOCK)
    wait_until(lambda: find_stock_row(inventory, product["drug_id"], receipt["lot"]))
    return product, receipt["lot"]


def find_invoice(invoices, invoice_code):
    body = invoices.search({"invoice_code": invoice_code}).json()
    return next((i for i in body["data"] if i["invoice_code"] == invoice_code), None)


def stock_quantity(inventory, product, lot):
    row = find_stock_row(inventory, product["drug_id"], lot)
    return row["quantity"] if row else None


def test_search_invoices_matches_schema(invoices):
    response = invoices.search(size=5)

    assert response.status_code == 200
    validate_schema(response.json(), "invoice_search")


def test_create_invoice_then_read_back(stocked_product, invoice_factory, invoices):
    product, lot = stocked_product

    invoice = invoice_factory(product, lot, quantity=2)

    validate_schema(invoice, "invoice_create")
    saved = wait_until(lambda: find_invoice(invoices, invoice["invoice_code"]),
                       message="Không thấy hoá đơn vừa tạo")
    assert saved["status"] == 2
    assert saved["amount"] == 2 * 2000
    assert saved["customer_id"] == factory.WALK_IN_CUSTOMER_ID
    line = saved["drg_invoice_details"][0]
    assert (line["drug_id"], line["lot"], line["quantity"]) == (product["drug_id"], lot, 2)


def test_invoice_reduces_stock(stocked_product, invoice_factory, inventory):
    product, lot = stocked_product

    invoice_factory(product, lot, quantity=2)

    wait_until(lambda: stock_quantity(inventory, product, lot) == STOCK - 2,
               message="Tồn kho chưa giảm sau khi bán")


def test_delete_invoice_restores_stock(stocked_product, invoice_factory, invoices, inventory, cleanup):
    product, lot = stocked_product
    invoice = invoice_factory(product, lot, quantity=2)
    wait_until(lambda: stock_quantity(inventory, product, lot) == STOCK - 2)

    response = invoices.delete_invoice(invoice["invoice_id"])

    assert response.status_code == 200
    cleanup.forget(("invoice", invoice["invoice_id"]))
    saved = wait_until(lambda: find_invoice(invoices, invoice["invoice_code"]))
    assert saved["status"] == 0
    wait_until(lambda: stock_quantity(inventory, product, lot) == STOCK,
               message="Tồn kho chưa được hoàn lại sau khi xoá hoá đơn")


def test_invoice_over_stock_returns_400(stocked_product, invoices, inventory, cleanup):
    product, lot = stocked_product
    row = find_stock_row(inventory, product["drug_id"], lot)

    response = invoices.create(factory.invoice_payload(product, row, quantity=STOCK + 1))

    if response.status_code == 200:
        invoice_id = response.json()["invoice_id"]
        cleanup.add(("invoice", invoice_id), "xoá hoá đơn lỡ tạo", lambda: invoices.delete_invoice(invoice_id))
    assert response.status_code == 400


def test_delete_unknown_invoice_returns_400(invoices):
    response = invoices.delete_invoice(UNKNOWN_ID)

    assert response.status_code == 400


def test_search_invoices_without_token_returns_401():
    response = InvoicesClient().search(size=1)

    assert response.status_code == 401


@pytest.mark.xfail(strict=True, raises=KnownBug,
                   reason="pay_reference không phải JSON hợp lệ làm server lỗi SQL, trả 500 thay vì 4xx")
def test_invoice_with_invalid_pay_reference_returns_4xx(stocked_product, invoices, inventory, cleanup):
    product, lot = stocked_product
    row = find_stock_row(inventory, product["drug_id"], lot)

    response = invoices.create(factory.invoice_payload(product, row, quantity=1, pay_reference=""))

    if response.status_code == 200:
        invoice_id = response.json()["invoice_id"]
        cleanup.add(("invoice", invoice_id), "xoá hoá đơn lỡ tạo", lambda: invoices.delete_invoice(invoice_id))
    raise_if_known_bug(response.status_code == 500, "invoice pay_reference rỗng -> 500")
    assert 400 <= response.status_code < 500
