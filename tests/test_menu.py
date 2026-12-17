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