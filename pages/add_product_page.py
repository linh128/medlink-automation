from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from pages.base_page import BasePage
from pages.product_detail_modal import ProductCreateModal


class AddProductPage(BasePage):
    """Trang 'Thêm sản phẩm kinh doanh': chọn thuốc từ danh mục chung,
    khai báo thông tin, rồi thêm cả danh sách vào nhà thuốc."""

    PATH = "/nhathuoc/sanpham/themmoi"
    TITLE = (By.XPATH, "//*[normalize-space(text())='Thêm sản phẩm kinh doanh']")
    SEARCH_BOX = (By.CSS_SELECTOR, ".form-select-search-input")
    SEARCH_INPUT = (By.CSS_SELECTOR, ".form-select-search-input input.ant-select-search__field")
    STAGED_ROWS = (By.CSS_SELECTOR, ".ant-table-tbody tr.ant-table-row")
    SUBMIT_BUTTON = (By.XPATH, "//button[starts-with(normalize-space(.),'Thêm sản phẩm (')]")

    def is_loaded(self):
        return self.wait_url_contains(self.PATH) and self.is_visible(self.TITLE)

    def search_drug(self, keyword):
        """Gõ từ khoá vào ô 'Thuốc từ danh mục'."""
        self.click(self.SEARCH_BOX)
        self.type(self.SEARCH_INPUT, keyword)

    def pick_drug(self, keyword, match_text):
        """Tìm thuốc và bấm vào kết quả có chứa match_text (vd số đăng ký),
        trả về popup 'Tạo mới sản phẩm'."""
        self.search_drug(keyword)

        # kết quả tải sau khi ngừng gõ; trong lúc chờ có thể hiện tạm
        # 'Không tìm thấy thuốc...', nên chờ đến khi có đúng mục cần tìm
        def find_match(_):
            return next((o for o in self.visible_options() if match_text in o.text), False)

        try:
            option = self.wait.until(find_match)
        except TimeoutException:
            shown = [o.text.splitlines()[0] for o in self.visible_options() if o.text]
            raise AssertionError(
                f"Không có kết quả nào chứa '{match_text}' khi tìm '{keyword}'. Kết quả: {shown}"
            )
        option.click()
        return ProductCreateModal(self.driver)

    def staged_rows(self):
        return [r.text for r in self.driver.find_elements(*self.STAGED_ROWS) if r.is_displayed()]

    def submit_button_text(self):
        return self.get_text(self.SUBMIT_BUTTON).strip()

    def submit(self):
        """Bấm 'Thêm sản phẩm (n)' > 'Đồng ý'. Trả về câu hỏi trong hộp xác nhận."""
        self.click(self.SUBMIT_BUTTON)
        return self.confirm_dialog("Đồng ý")
