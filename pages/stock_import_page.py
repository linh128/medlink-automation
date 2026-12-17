import re

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from pages.base_page import BasePage


def to_number(text):
    """'120,000,000 ₫' -> 120000000"""
    digits = re.sub(r"[^\d]", "", text or "")
    return int(digits) if digits else 0


class StockImportListPage(BasePage):
    """Trang 'Lịch sử nhập kho' (Quản lý kho > Nhập kho)."""

    PATH = "/nhathuoc/kho/nhapkho"
    TITLE = (By.XPATH, "//*[normalize-space(text())='Lịch sử nhập kho']")
    ADD_BUTTON = (By.XPATH, "//button[normalize-space(.)='Thêm mới']")
    ROWS = (By.CSS_SELECTOR, ".ant-table-tbody tr.ant-table-row")
    # thứ tự cột trong bảng
    COLUMNS = ("stt", "code", "type", "supplier", "reference", "actual_date",
               "created_at", "debt", "total", "creator", "status")

    def is_loaded(self):
        return self.wait_url_contains(self.PATH) and self.is_visible(self.TITLE)

    def wait_rows(self):
        try:
            self.wait.until(lambda d: [r for r in d.find_elements(*self.ROWS) if r.is_displayed()])
        except TimeoutException:
            pass

    def receipts(self):
        """Danh sách phiếu trên trang hiện tại, mỗi phiếu là dict theo COLUMNS."""
        self.wait_rows()
        result = []
        for row in self.driver.find_elements(*self.ROWS):
            cells = [c.text.strip() for c in row.find_elements(By.TAG_NAME, "td")]
            result.append(dict(zip(self.COLUMNS, cells)))
        return result

    def receipt_codes(self):
        return [r["code"] for r in self.receipts()]

    def open_form(self):
        self.click(self.ADD_BUTTON)
        return StockImportFormPage(self.driver)


class StockImportFormPage(BasePage):
    """Trang tạo phiếu nhập kho."""

    PATH = "/nhathuoc/kho/taophieunhapkho"
    SEARCH_BOX = (By.CSS_SELECTOR, ".form-select-search-input")
    SEARCH_INPUT = (By.CSS_SELECTOR, ".form-select-search-input input.ant-select-search__field")
    ROWS = (By.CSS_SELECTOR, ".ant-table-tbody tr.ant-table-row")
    TOTAL_VALUE = (
        By.XPATH,
        "//*[normalize-space(text())='Tổng giá trị']/following::*[contains(.,'₫')][1]",
    )
    SUBMIT_BUTTON = (By.XPATH, "//button[normalize-space(.)='Nhập kho']")

    # ô nhập trên dòng sản phẩm
    LOT = (By.CSS_SELECTOR, "input[placeholder='Số lô']")
    EXPIRY = (By.CSS_SELECTOR, "input[placeholder='HSD']")
    QUANTITY = (By.CSS_SELECTOR, "input[placeholder='Nhập...']")

    def is_loaded(self):
        return self.wait_url_contains(self.PATH) and self.is_visible(self.SEARCH_BOX)

    def add_product(self, keyword, name):
        """Tìm thuốc trong kho và bấm vào kết quả có tên đúng bằng name."""
        self.click(self.SEARCH_BOX)
        self.type(self.SEARCH_INPUT, keyword)

        def find_match(_):
            return next(
                (o for o in self.visible_options() if o.text.splitlines()[:1] == [name]),
                False,
            )

        try:
            option = self.wait.until(find_match)
        except TimeoutException:
            shown = [o.text.splitlines()[0] for o in self.visible_options() if o.text]
            raise AssertionError(f"Không thấy thuốc '{name}' khi tìm '{keyword}'. Kết quả: {shown}")
        option.click()
        self.wait.until(lambda d: self.product_rows())

    def product_rows(self):
        return [r for r in self.driver.find_elements(*self.ROWS) if r.is_displayed()]

    def _row(self, index):
        # tìm lại dòng mỗi lần vì React vẽ lại dòng khi giá trị thay đổi
        return self.product_rows()[index]

    def _cells(self, index):
        # cột: + | STT | Tên | Số lô | HSD | Số lượng | Đơn vị | Giá nhập | Giảm giá | VAT | Tổng tiền | xoá
        return self._row(index).find_elements(By.TAG_NAME, "td")

    def fill_row(self, index, lot, expiry, quantity, unit, price):
        self.type_into(self._row(index).find_element(*self.LOT), lot)
        self.pick_date(self._row(index).find_element(*self.EXPIRY), expiry)
        self.type_into(self._row(index).find_element(*self.QUANTITY), quantity)
        unit_select = self._cells(index)[6].find_element(By.CSS_SELECTOR, ".ant-select")
        if unit_select.text.strip() != unit:
            self.choose_option(unit_select, unit)
        price_input = self._cells(index)[7].find_element(By.TAG_NAME, "input")
        if to_number(price_input.get_attribute("value")) != price:
            self.type_into(price_input, price)

    def row_values(self, index):
        cells = self._cells(index)
        value = lambda i: cells[i].find_element(By.TAG_NAME, "input").get_attribute("value")
        return dict(
            name=cells[2].text.strip(),
            lot=value(3),
            expiry=value(4),
            quantity=to_number(value(5)),
            unit=cells[6].text.strip(),
            price=to_number(value(7)),
            total=to_number(value(10)),
        )

    def total_value(self):
        return to_number(self.get_text(self.TOTAL_VALUE))

    def submit(self):
        """Bấm 'Nhập kho' > 'Xác nhận'. Trả về nội dung hộp xác nhận."""
        self.click(self.SUBMIT_BUTTON)
        return self.confirm_dialog("Xác nhận")
