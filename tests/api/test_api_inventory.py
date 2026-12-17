"""Phiếu nhập kho: tạo, đọc lại, tồn kho, huỷ."""
from api.inventory_client import InventoryClient
from tests.api.helpers import find_stock_row
from utils.schema_validator import validate_schema
from utils.waiter import wait_until

UNKNOWN_ID = 987654321


def find_receipt(inventory, import_id, lot):
    body = inventory.search_imports({"lot": lot}).json()
    return next((r for r in body["data"] if r["import_id"] == import_id), None)


def test_search_receipts_matches_schema(inventory):
    response = inventory.search_imports(size=5)

    assert response.status_code == 200
    validate_schema(response.json(), "import_search")


def test_create_receipt_then_read_back(product_factory, receipt_factory, inventory):
    product = product_factory()

    receipt = receipt_factory(product, quantity=24, price=1000)

    validate_schema(receipt, "import_create")
    assert receipt["import_type"] == "ORD"
    saved = wait_until(lambda: find_receipt(inventory, receipt["import_id"], receipt["lot"]),
                       message="Không thấy phiếu nhập vừa tạo")
    assert saved["status"] == 2
    assert saved["amount"] == 24 * 1000
    detail = saved["drg_inv_import_details"][0]
    assert (detail["drug_id"], detail["lot"], detail["quantity"]) == (product["drug_id"], receipt["lot"], 24)


def test_receipt_adds_stock(product_factory, receipt_factory, inventory):
    product = product_factory()

    receipt = receipt_factory(product, quantity=24)

    row = wait_until(lambda: find_stock_row(inventory, product["drug_id"], receipt["lot"]),
                     message="Lô vừa nhập chưa có trong tồn kho")
    assert row["quantity"] == 24
    validate_schema(inventory.stock({"drug_id": product["drug_id"]}).json(), "stock_list")


def test_cancel_receipt_removes_stock(product_factory, receipt_factory, inventory, cleanup):
    product = product_factory()
    receipt = receipt_factory(product, quantity=24)
    wait_until(lambda: find_stock_row(inventory, product["drug_id"], receipt["lot"]))

    response = inventory.cancel_import(receipt["import_id"])

    assert response.status_code == 200
    cleanup.forget(("receipt", receipt["import_id"]))
    saved = wait_until(lambda: find_receipt(inventory, receipt["import_id"], receipt["lot"]))
    assert saved["status"] == 0
    wait_until(lambda: find_stock_row(inventory, product["drug_id"], receipt["lot"]) is None,
               message="Lô vẫn còn tồn kho sau khi huỷ phiếu")


def test_create_receipt_without_products_returns_400(inventory):
    response = inventory.create_import({"info": {"import_type": "ORD", "pay_method": "CS"}, "products": []})

    assert response.status_code == 400


def test_cancel_unknown_receipt_returns_400(inventory):
    response = inventory.cancel_import(UNKNOWN_ID)

    assert response.status_code == 400


def test_search_receipts_without_token_returns_401():
    response = InventoryClient().search_imports(size=1)

    assert response.status_code == 401
