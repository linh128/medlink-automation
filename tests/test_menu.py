from pages.category_page import CategoryPage


def test_open_product_category(home):
    home.open_submenu_item("Sản phẩm", "Danh mục")

    page = CategoryPage(home.driver)
    assert page.wait_url_contains(CategoryPage.PATH), (
        f"URL hiện tại: {home.driver.current_url}"
    )
    assert page.is_visible(CategoryPage.TITLE), "Không thấy tiêu đề Danh mục sản phẩm"
    assert page.is_visible(CategoryPage.TABLE_HEADER), "Không thấy bảng sản phẩm"