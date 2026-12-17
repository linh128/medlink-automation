import re

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from pages.base_page import BasePage


def to_number(text):
    """'480,000 ₫' -> 480000"""
    digits = re.sub(r"[^\d]", "", text or "")
    return int(digits) if digits else 0


class InvoiceListPage(BasePage):
    """Trang 'Tra cứu hóa đơn' (menu Hoá đơn)."""

    PATH = "/nhathuoc/hoadon"
    TITLE = (By.XPATH, "//*[normalize-space(text())='Tra cứu hóa đơn']")
    RETAIL_BUTTON = (By.XPATH, "//button[normalize-space(.)='Tạo đơn bán lẻ']")
    ROWS = (By.CSS_SELECTOR, ".ant-table-tbody tr.ant-table-row")
    COLUMNS = ("code", "customer_code", "customer", "phone", "payment", "points",
               "discount", "total", "type", "created_at", "status")

    def is_loaded(self):
        return self.wait_url_contains(self.PATH) and self.is_visible(self.TITLE)

    def invoices(self):
        """Các hóa đơn trên trang hiện tại (bỏ dòng 'Tổng tiền' ở đầu bảng)."""
        try:
            self.wait.until(lambda d: len(d.find_elements(*self.ROWS)) > 1)
        except TimeoutException:
            pass
        result = []
        for row in self.driver.find_elements(*self.ROWS):
            cells = [c.text.strip() for c in row.find_elements(By.TAG_NAME, "td")]
            if cells and cells[0].startswith("INV"):
                result.append(dict(zip(self.COLUMNS, cells)))
        return result

    def invoice_codes(self):
        return [i["code"] for i in self.invoices()]

    def open_retail_form(self):
        self.click(self.RETAIL_BUTTON)
        return RetailInvoicePage(self.driver)


class CustomerModal(BasePage):
    """Popup 'Thêm khách hàng mới' (nút + cạnh ô tìm khách hàng)."""

    ROOT = ("//div[contains(@class,'ant-modal-content')]"
            "[.//div[contains(@class,'ant-modal-title') and normalize-space(.)='Thêm khách hàng mới']]")
    TITLE = (By.XPATH, ROOT + "//div[contains(@class,'ant-modal-title')]")
    NAME = (By.ID, "advanced_search_customer_name")
    PHONE = (By.ID, "advanced_search_phone_no")
    SUBMIT = (By.XPATH, ROOT + "//button[normalize-space(.)='Thêm mới']")

    def is_open(self):
        return self.is_visible(self.TITLE)

    def create(self, name, phone):
        """Nhập tên, SĐT > Thêm mới > Đồng ý. Trả về câu hỏi trong hộp xác nhận."""
        self.type(self.NAME, name)
        self.type(self.PHONE, phone)
        self.click(self.SUBMIT)
        question = self.confirm_dialog("Đồng ý")
        self.wait.until(lambda d: not any(e.is_displayed() for e in d.find_elements(*self.TITLE)))
        return question


class RetailInvoicePage(BasePage):
    """Trang 'Bán hàng' tạo hóa đơn bán lẻ."""

    PATH = "/nhathuoc/taohoadon"
    SEARCH_BOX = (By.CSS_SELECTOR, ".form-select-search-input")
    SEARCH_INPUT = (By.CSS_SELECTOR, ".form-select-search-input input.ant-select-search__field")
    ROWS = (By.CSS_SELECTOR, ".ant-table-tbody tr.ant-table-row")
    CUSTOMER_INPUT = (By.CSS_SELECTOR, "input[placeholder='Tìm khách hàng']")
    ADD_CUSTOMER_BUTTON = (By.XPATH, "//input[@placeholder='Tìm khách hàng']/following::button[1]")
    GRAND_TOTAL = (By.XPATH, "//*[normalize-space(text())='Thành tiền']/following::*[contains(.,'₫')][1]")
    REMAINING = (By.XPATH, "//*[normalize-space(text())='Còn thiếu']/following::*[contains(.,'₫')][1]")
    SUBMIT_BUTTON = (By.XPATH, "//button[normalize-space(.)='Tạo mới']")

    # cột của dòng sản phẩm
    COL_NAME, COL_LOT, COL_STOCK, COL_UNIT, COL_PRICE, COL_QTY = 2, 3, 5, 6, 7, 8

    def is_loaded(self):
        return self.wait_url_contains(self.PATH) and self.is_visible(self.SEARCH_BOX)

    @staticmethod
    def _lot_info(option_text):
        """Đọc 'HSD: 15/06/2027- Số lô: QA-001- Tồn: 59999 Viên' trong 1 kết quả tìm kiếm."""
        lot = re.search(r"Số lô:\s*(.+?)-\s*Tồn", option_text)  # số lô có thể chứa '-', vd QA-001
        stock = re.search(r"Tồn:\s*([\d.,]+)", option_text)
        return (lot.group(1).strip() if lot else ""), (float(stock.group(1).replace(",", "")) if stock else 0)

    def add_product(self, keyword, name, min_stock):
        """Tìm thuốc, chọn lô đầu tiên còn tồn >= min_stock (tính theo đơn vị cơ bản).
        Trả về số lô đã chọn."""
        self.click(self.SEARCH_BOX)
        self.type(self.SEARCH_INPUT, keyword)

        def find_lot(_):
            for o in self.visible_options():
                lines = o.text.splitlines()
                if lines[:1] == [name] and self._lot_info(o.text)[1] >= min_stock:
                    return o
            return False

        try:
            option = self.wait.until(find_lot)
        except TimeoutException:
            shown = [o.text.replace("\n", " | ") for o in self.visible_options()]
            raise AssertionError(f"Không có lô '{name}' nào còn tồn >= {min_stock}. Kết quả: {shown}")
        lot = self._lot_info(option.text)[0]
        option.click()
        self.wait.until(lambda d: self.product_rows())
        return lot

    def product_rows(self):
        # bảng có thêm dòng tổng ở cuối, dòng sản phẩm là dòng có đủ cột
        return [r for r in self.driver.find_elements(*self.ROWS)
                if r.is_displayed() and len(r.find_elements(By.TAG_NAME, "td")) > self.COL_QTY]

    def _cell(self, index, col):
        return self.product_rows()[index].find_elements(By.TAG_NAME, "td")[col]

    def set_unit(self, index, unit):
        select = self._cell(index, self.COL_UNIT).find_element(By.CSS_SELECTOR, ".ant-select")
        if select.text.strip() != unit:
            self.choose_option(select, unit)
            self.wait.until(lambda d: self._cell(index, self.COL_UNIT).text.strip() == unit)

    def set_quantity(self, index, quantity):
        self.type_into(self._cell(index, self.COL_QTY).find_element(By.TAG_NAME, "input"), quantity)

    def row_values(self, index):
        value = lambda col: self._cell(index, col).find_element(By.TAG_NAME, "input").get_attribute("value")
        return dict(
            name=self._cell(index, self.COL_NAME).text.strip(),
            lot=self._cell(index, self.COL_LOT).text.strip(),
            unit=self._cell(index, self.COL_UNIT).text.strip(),
            price=to_number(value(self.COL_PRICE)),
            quantity=to_number(value(self.COL_QTY)),
        )

    def grand_total(self):
        return to_number(self.get_text(self.GRAND_TOTAL))

    def remaining(self):
        return to_number(self.get_text(self.REMAINING))

    def open_add_customer(self):
        self.click(self.ADD_CUSTOMER_BUTTON)
        return CustomerModal(self.driver)

    def customer_name(self):
        return self.find(self.CUSTOMER_INPUT).get_attribute("value")

    def submit(self):
        """Bấm 'Tạo mới' > 'Đồng ý'. Trả về nội dung hộp xác nhận."""
        self.click(self.SUBMIT_BUTTON)
        return self.confirm_dialog("Đồng ý")
