import re

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from pages.base_page import BasePage
from pages.add_product_page import AddProductPage
from pages.product_detail_modal import ProductDetailModal


class CategoryPage(BasePage):
    PATH = "/nhathuoc/sanpham/danhmuc"
    TITLE = (By.XPATH, "//*[normalize-space(text())='Danh mục sản phẩm']")
    TABLE_HEADER = (By.XPATH, "//*[normalize-space(text())='Mã sản phẩm']")
    ADD_BUTTON = (By.XPATH, "//button[normalize-space(.)='Thêm sản phẩm kinh doanh']")
    # dòng dữ liệu trong bảng (Ant Design), không tính dòng "không có dữ liệu"
    PRODUCT_ROWS = (By.CSS_SELECTOR, ".ant-table-tbody tr.ant-table-row")
    # dòng "Có N sản phẩm" phía trên bảng; React tách số ra text node riêng
    # nên phải so trên toàn bộ chữ của thẻ (.), không dùng text()
    PRODUCT_COUNT = (
        By.XPATH,
        "//h4[starts-with(normalize-space(.),'Có ') "
        "and contains(normalize-space(.),'sản phẩm')]",
    )

    def product_row_count(self):
        """Chờ bảng tải xong dữ liệu, trả về số dòng sản phẩm (0 nếu bảng trống)."""
        try:
            self.wait.until(
                lambda d: [
                    r for r in d.find_elements(*self.PRODUCT_ROWS) if r.is_displayed()
                ]
            )
        except TimeoutException:
            return 0
        return len(
            [r for r in self.driver.find_elements(*self.PRODUCT_ROWS) if r.is_displayed()]
        )

    def product_total(self):
        """Đọc số N trong dòng 'Có N sản phẩm', không đọc được thì trả về 0."""
        if not self.is_visible(self.PRODUCT_COUNT):
            return 0
        match = re.search(r"\d+", self.get_text(self.PRODUCT_COUNT))
        return int(match.group()) if match else 0

    def open_product_detail(self, index=0):
        """Bấm vào tên sản phẩm ở dòng thứ index để mở popup chi tiết.
        Trả về (mã, tên) của dòng đó và popup."""
        row = [
            r for r in self.driver.find_elements(*self.PRODUCT_ROWS) if r.is_displayed()
        ][index]
        cells = row.find_elements(By.TAG_NAME, "td")
        # cột: chọn | hình ảnh | mã | tên | ...
        code, name = cells[2].text.strip(), cells[3].text.strip()
        cells[3].click()
        return code, name, ProductDetailModal(self.driver)

    def open_page(self):
        """Vào thẳng trang Danh mục và chờ bảng tải xong."""
        self.open(self.PATH)
        self.wait_url_contains(self.PATH)
        self.is_visible(self.TABLE_HEADER)
        self.product_row_count()

    def open_add_page(self):
        self.click(self.ADD_BUTTON)
        return AddProductPage(self.driver)

    def find_row(self, code):
        """Dòng sản phẩm có mã đúng bằng code (cột thứ 3), không có thì None."""
        for row in self.driver.find_elements(*self.PRODUCT_ROWS):
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) > 3 and cells[2].text.strip() == code:
                return row
        return None

    def has_product(self, code):
        self.product_row_count()
        return self.find_row(code) is not None

    def row_values(self, code):
        """Chữ trong các cột của dòng sản phẩm, bỏ cột chọn và hình ảnh."""
        row = self.find_row(code)
        return [c.text.strip() for c in row.find_elements(By.TAG_NAME, "td")[2:]]

    def open_product(self, code):
        """Bấm vào tên sản phẩm có mã code, trả về popup chi tiết."""
        row = self.find_row(code)
        assert row is not None, f"Không thấy sản phẩm '{code}' trong danh mục"
        row.find_elements(By.TAG_NAME, "td")[3].click()
        modal = ProductDetailModal(self.driver)
        assert modal.is_open(), "Không mở được popup 'Chi tiết thuốc'"
        modal.wait.until(lambda d: modal.product_code() == code)
        return modal

