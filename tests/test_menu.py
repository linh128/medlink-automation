import pytest

from pages.category_page import CategoryPage
from utils.data_reader import load_json

menu_items = load_json("menu_data.json")


def test_open_product_category(home):
    home.open_submenu_item("Sản phẩm", "Danh mục")

    page = CategoryPage(home.driver)
    assert page.wait_url_contains(CategoryPage.PATH), (
        f"URL hiện tại: {home.driver.current_url}"
    )
    assert page.is_visible(CategoryPage.TITLE), "Không thấy tiêu đề Danh mục sản phẩm"
    assert page.is_visible(CategoryPage.TABLE_HEADER), "Không thấy bảng sản phẩm"
    # chỉ tính là thành công khi bảng có sản phẩm
    rows = page.product_row_count()
    assert rows > 0, "Bảng danh mục không có sản phẩm nào"
    total = page.product_total()
    assert total > 0, "Dòng 'Có N sản phẩm' không có hoặc N = 0"


def test_view_product_detail(home):
    home.open_submenu_item("Sản phẩm", "Danh mục")
    page = CategoryPage(home.driver)
    assert page.product_row_count() > 0, "Bảng danh mục không có sản phẩm nào"

    code, name, modal = page.open_product_detail(0)

    assert modal.is_open(), "Không mở được popup 'Chi tiết thuốc'"
    assert modal.missing(modal.TABS, modal.tab) == [], "Thiếu tab"
    assert modal.active_tab() == "Thông tin cơ bản"
    # popup phải hiển thị đúng sản phẩm vừa bấm
    assert modal.product_code() == code
    assert modal.product_name() == name
    assert modal.missing(modal.FIELD_LABELS, modal.label) == [], "Thiếu trường thông tin"
    assert modal.missing(modal.UNIT_HEADERS, modal.unit_header) == [], (
        "Thiếu cột bảng đơn vị"
    )
    assert modal.missing(modal.BUTTONS, modal.button) == [], "Thiếu nút"


@pytest.mark.parametrize(
    "case",
    menu_items,
    ids=[c["id"] for c in menu_items],
)
def test_open_menu_item(home, case):
    home.open_item(case.get("parent"), case["item"])

    assert home.wait_url_contains(case["path"]), (
        f"URL hiện tại: {home.driver.current_url}"
    )
    assert home.is_menu_selected(case["item"]), (
        f"Mục '{case['item']}' không được chọn trên menu"
    )