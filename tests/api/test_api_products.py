"""Sản phẩm: danh sách, tạo, sửa, xoá."""
import pytest

from api.exceptions import KnownBug, raise_if_known_bug
from utils import api_data_factory as factory
from utils.schema_validator import validate_schema
from utils.waiter import wait_until

UNKNOWN_ID = 987654321


def find_by_code(products, code):
    """product/list lọc kiểu 'chứa' nên phải so đúng mã."""
    return [p for p in products.list({"drg_drug_cd": code}).json()["data"] if p["drg_drug_cd"] == code]


def test_list_products_matches_schema(products):
    response = products.list(size=5)

    assert response.status_code == 200
    body = response.json()
    validate_schema(body, "product_list")
    assert len(body["data"]) <= 5


def test_create_product_returns_created_item(products, cleanup):
    payload = factory.product_payload()
    code = payload["new_drugs"][0]["drg_drug_cd"]

    response = products.create(payload)

    assert response.status_code == 200
    body = response.json()
    validate_schema(body, "product_create")
    drug_id = body[0]["drug_id"]
    cleanup.add(("product", drug_id), f"xoá sản phẩm {code}", lambda: products.delete_product(drug_id))
    assert body[0]["drg_drug_cd"] == code


def test_created_product_can_be_read_back(product_factory, products):
    product = product_factory(concentration="250mg")

    found = find_by_code(products, product["drg_drug_cd"])
    assert len(found) == 1
    saved = found[0]
    assert saved["drg_drug_name"] == product["drg_drug_name"]
    assert saved["concentration"] == "250mg"
    assert saved["status"] == 1
    assert sorted((u["unit_name"], u["unit_qty"], u["price"]) for u in saved["drug_units"]) == [
        ("Viên", 1, 2000), ("Vỉ", 12, 24000)
    ]

    detail = products.detail(product["drug_id"])
    assert detail.status_code == 200
    validate_schema(detail.json(), "product_detail")
    assert detail.json()["drg_drug_cd"] == product["drg_drug_cd"]


def test_update_product_then_read_new_value(product_factory, products):
    product = product_factory()

    response = products.update_info(factory.update_info_payload(product, concentration="650mg"))

    assert response.status_code == 200
    validate_schema(response.json(), "message")
    updated = wait_until(
        lambda: [p for p in find_by_code(products, product["drg_drug_cd"]) if p["concentration"] == "650mg"],
        message="Hàm lượng chưa được cập nhật",
    )
    assert updated[0]["drug_id"] == product["drug_id"]


def test_delete_product_then_it_is_gone(product_factory, products, cleanup):
    product = product_factory()

    response = products.delete_product(product["drug_id"])

    assert response.status_code == 200
    cleanup.forget(("product", product["drug_id"]))
    wait_until(lambda: not find_by_code(products, product["drg_drug_cd"]),
               message="Sản phẩm vẫn còn trong danh sách sau khi xoá")


def test_create_product_without_name_returns_400(products, cleanup):
    payload = factory.product_payload()
    del payload["new_drugs"][0]["drg_drug_name"]

    response = products.create(payload)

    if response.status_code == 200:  # lỡ tạo được thì vẫn dọn
        for item in response.json():
            cleanup.add(("product", item["drug_id"]), "xoá sản phẩm lỡ tạo",
                        lambda i=item["drug_id"]: products.delete_product(i))
    assert response.status_code == 400


def test_create_product_with_duplicate_code_returns_400(product_factory, products, cleanup):
    product = product_factory()

    response = products.create(factory.product_payload(code=product["drg_drug_cd"]))

    if response.status_code == 200:
        for item in response.json():
            cleanup.add(("product", item["drug_id"]), "xoá sản phẩm trùng",
                        lambda i=item["drug_id"]: products.delete_product(i))
    assert response.status_code == 400
    assert len(find_by_code(products, product["drg_drug_cd"])) == 1


@pytest.mark.xfail(strict=True, raises=KnownBug,
                   reason="Server trả 500 thay vì 4xx khi xem chi tiết sản phẩm không tồn tại")
def test_detail_of_unknown_product_returns_4xx(products):
    response = products.detail(UNKNOWN_ID)

    raise_if_known_bug(response.status_code == 500, "product/detail id không tồn tại -> 500")
    assert 400 <= response.status_code < 500


@pytest.mark.xfail(strict=True, raises=KnownBug,
                   reason="Server trả 500 thay vì 4xx khi xoá sản phẩm không tồn tại")
def test_delete_unknown_product_returns_4xx(products):
    response = products.delete_product(UNKNOWN_ID)

    raise_if_known_bug(response.status_code == 500, "product/delete id không tồn tại -> 500")
    assert 400 <= response.status_code < 500
