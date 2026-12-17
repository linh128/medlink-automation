import warnings
from pathlib import Path

import pytest

from api.auth_client import AuthClient
from api.inventory_client import InventoryClient
from api.invoices_client import InvoicesClient
from api.products_client import ProductsClient
from config.config import MEDLINK_CLIENT_ID, MEDLINK_CLIENT_SECRET, MEDLINK_PASS, MEDLINK_USER
from tests.api.helpers import find_stock_row
from utils import api_data_factory as factory
from utils.waiter import wait_until

API_DIR = Path(__file__).resolve().parent


def pytest_collection_modifyitems(items):
    # hook này nhận toàn bộ items của phiên (cả test UI), nên lọc theo đường dẫn
    for item in items:
        if API_DIR in Path(item.path).resolve().parents:
            item.add_marker(pytest.mark.api)


# ---------- xác thực ----------
@pytest.fixture(scope="session")
def client_credentials():
    if not (MEDLINK_CLIENT_ID and MEDLINK_CLIENT_SECRET):
        pytest.skip("Thiếu MEDLINK_CLIENT_ID / MEDLINK_CLIENT_SECRET trong .env")
    return MEDLINK_CLIENT_ID, MEDLINK_CLIENT_SECRET


@pytest.fixture(scope="session")
def token(client_credentials):
    """Đăng nhập 1 lần cho cả phiên. Không bao giờ in token hay body đăng nhập."""
    response = AuthClient().login(MEDLINK_USER, MEDLINK_PASS, *client_credentials)
    if response.status_code != 200:
        pytest.fail(f"Đăng nhập API thất bại: HTTP {response.status_code}", pytrace=False)
    return response.json()["access_token"]


@pytest.fixture(scope="session")
def products(token):
    return ProductsClient(token)


@pytest.fixture(scope="session")
def inventory(token):
    return InventoryClient(token)


@pytest.fixture(scope="session")
def invoices(token):
    return InvoicesClient(token)


# ---------- dọn dữ liệu ----------
class Cleanup:
    """Danh sách thao tác dọn, chạy NGƯỢC thứ tự đăng ký (hoá đơn -> phiếu nhập -> sản phẩm)."""

    def __init__(self):
        self._actions = []  # (khoá, mô tả, hàm)

    def add(self, key, description, action):
        self._actions.append((key, description, action))

    def forget(self, key):
        """Bỏ 1 thao tác khi test đã tự dọn (vd test xoá/huỷ chính dữ liệu đó)."""
        self._actions = [a for a in self._actions if a[0] != key]

    def run(self):
        for _, description, action in reversed(self._actions):
            try:
                response = action()
                if response is not None and response.status_code >= 400:
                    warnings.warn(f"Dọn '{description}' trả HTTP {response.status_code}")
            except Exception as exc:  # teardown không được làm hỏng test khác
                warnings.warn(f"Dọn '{description}' lỗi: {type(exc).__name__}")
        self._actions.clear()


@pytest.fixture
def cleanup():
    registry = Cleanup()
    yield registry
    registry.run()  # chạy cả khi test fail; không assert ở đây


# ---------- factory tạo dữ liệu qua API ----------
def _find_product(products, code):
    """product/list lọc theo kiểu 'chứa', nên lọc lại đúng mã."""
    body = products.list({"drg_drug_cd": code}).json()
    return next((p for p in body["data"] if p["drg_drug_cd"] == code), None)


@pytest.fixture
def product_factory(products, cleanup):
    def create(**fields):
        payload = factory.product_payload(**fields)
        code = payload["new_drugs"][0]["drg_drug_cd"]
        response = products.create(payload)
        assert response.status_code == 200, f"Tạo sản phẩm: HTTP {response.status_code}"
        drug_id = response.json()[0]["drug_id"]
        cleanup.add(("product", drug_id), f"xoá sản phẩm {code}", lambda: products.delete_product(drug_id))
        # đọc lại bản đầy đủ (có drug_unit_id) để dùng cho phiếu nhập / hoá đơn
        return wait_until(lambda: _find_product(products, code), message=f"Không thấy sản phẩm {code}")
    return create


@pytest.fixture
def receipt_factory(inventory, cleanup):
    def create(product, quantity=24, price=1000):
        payload = factory.import_payload(product, quantity=quantity, price=price)
        response = inventory.create_import(payload)
        assert response.status_code == 200, f"Tạo phiếu nhập: HTTP {response.status_code}"
        receipt = response.json()
        import_id = receipt["import_id"]
        cleanup.add(("receipt", import_id), f"huỷ phiếu nhập {receipt['import_code']}",
                    lambda: inventory.cancel_import(import_id))
        receipt["lot"] = payload["products"][0]["lot"]
        return receipt
    return create


@pytest.fixture
def invoice_factory(invoices, inventory, cleanup):
    def create(product, lot, quantity=1, **invoice_fields):
        stock_row = wait_until(lambda: find_stock_row(inventory, product["drug_id"], lot),
                               message=f"Lô {lot} chưa có trong tồn kho")
        payload = factory.invoice_payload(product, stock_row, quantity=quantity, **invoice_fields)
        response = invoices.create(payload)
        assert response.status_code == 200, f"Tạo hoá đơn: HTTP {response.status_code}"
        invoice = response.json()
        invoice_id = invoice["invoice_id"]
        invoice["lot"] = lot
        cleanup.add(("invoice", invoice_id), f"xoá hoá đơn {invoice.get('invoice_code')}",
                    lambda: invoices.delete_invoice(invoice_id))
        return invoice
    return create
