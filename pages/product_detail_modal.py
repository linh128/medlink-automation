from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class ProductForm(BasePage):
    """Phần chung của popup 'Tạo mới sản phẩm' và 'Chi tiết thuốc':
    cùng bố cục form, chỉ khác tiêu đề và tiền tố id của các ô."""

    MODAL_TITLE = ""
    ID_PREFIX = ""

    # tên ô -> phần đuôi id trên trang
    FIELDS = {
        "code": "drg_drug_cd",
        "name": "drg_drug_name",
        "concentration": "concentration",
        "active_ingredient": "active_ingredient",
        "package": "package_desc",
        "registration_no": "license_cd",
        "company": "company_name",
        "barcode": "drg_barcode",
        "dqg_code": "drg_ref_cd",
        "uses": "drug_uses",
    }
    SELECTS = {
        "drug_kind": "drug_kind",      # Ngành hàng
        "drug_group": "drug_group",    # Phân nhóm
        "dosage_form": "description",  # Bào chế
        "vat": "vat_percent",
    }

    @property
    def ROOT(self):
        return (
            "//div[contains(@class,'ant-modal-content')]"
            "[.//div[contains(@class,'ant-modal-title') "
            f"and normalize-space(.)='{self.MODAL_TITLE}']]"
        )

    @property
    def TITLE(self):
        return (By.XPATH, self.ROOT + "//div[contains(@class,'ant-modal-title')]")

    @property
    def UNIT_ROWS(self):
        return (By.XPATH, self.ROOT + "//tbody/tr[contains(@class,'ant-table-row')]")

    def field(self, name):
        return (By.ID, self.ID_PREFIX + self.FIELDS[name])

    def select(self, name):
        return (By.ID, self.ID_PREFIX + self.SELECTS[name])

    def button(self, text):
        return (By.XPATH, self.ROOT + f"//button[normalize-space(.)='{text}']")

    # ---------- đọc ----------
    def is_open(self):
        return self.is_visible(self.TITLE)

    def is_closed(self):
        try:
            self.wait.until(lambda d: not any(
                e.is_displayed() for e in d.find_elements(*self.TITLE)
            ))
            return True
        except Exception:
            return False

    def value(self, name):
        return self.find(self.field(name)).get_attribute("value")

    def selected(self, name):
        """Chữ đang hiển thị trên dropdown."""
        return self.find(self.select(name)).text.strip()

    def is_editable(self, name):
        return self.find(self.field(name)).get_attribute("disabled") is None

    def unit_rows(self):
        return self.driver.find_elements(*self.UNIT_ROWS)

    def units(self):
        """Đọc bảng đơn vị: [{unit, conversion, buy, sell, warning}, ...] (số đã bỏ dấu phẩy)."""
        result = []
        for row in self.unit_rows():
            unit = row.find_element(By.CSS_SELECTOR, ".ant-select").text.strip()
            values = [
                int(i.get_attribute("value").replace(",", "") or 0)
                for i in row.find_elements(By.CSS_SELECTOR, "input.ant-input")
            ]
            conversion, buy, sell, warning = values[:4]
            result.append(dict(unit=unit, conversion=conversion, buy=buy,
                               sell=sell, warning=warning))
        return result

    # ---------- nhập ----------
    def fill(self, name, text):
        self.type(self.field(name), text)

    def choose(self, name, option_text):
        self.choose_option(self.find(self.select(name)), option_text)

    def _row_inputs(self, index):
        # tìm lại dòng mỗi lần: đổi đơn vị làm React vẽ lại dòng, element cũ bị "stale"
        return self.unit_rows()[index].find_elements(By.CSS_SELECTOR, "input.ant-input")

    def set_unit_value(self, index, column, value):
        """column: 0 = giá trị quy đổi, 1 = giá nhập, 2 = giá bán, 3 = cảnh báo tồn kho."""
        self.type_into(self._row_inputs(index)[column], value, delay=0.03)

    def set_units(self, units, stock_warning):
        """Điền bảng đơn vị theo thứ tự: dòng 0 là đơn vị cơ bản."""
        while len(self.unit_rows()) < len(units):
            count = len(self.unit_rows())
            self.click(self.button("Thêm đơn vị"))
            self.wait.until(lambda d: len(self.unit_rows()) > count)

        for i, u in enumerate(units):
            row = self.unit_rows()[i]
            if row.find_element(By.CSS_SELECTOR, ".ant-select").text.strip() != u["unit"]:
                self.choose_option(row.find_element(By.CSS_SELECTOR, ".ant-select"), u["unit"])
            if i > 0:  # giá trị quy đổi của đơn vị cơ bản luôn là 1 và bị khoá
                self.set_unit_value(i, 0, u["conversion"])
            self.set_unit_value(i, 1, u["buy"])
            self.set_unit_value(i, 2, u["sell"])

        # cảnh báo tồn kho tự quy đổi giữa các đơn vị, nên chỉ nhập ở đơn vị cơ bản, nhập sau cùng
        self.set_unit_value(0, 3, stock_warning)

    def close(self):
        """Đóng popup bằng nút X góc phải."""
        self.click((By.XPATH, self.ROOT + "//button[contains(@class,'ant-modal-close')]"))
        self.is_closed()

    def click_button(self, text):
        self.click(self.button(text))

    def missing(self, texts, locator_fn):
        """Trả về danh sách các mục không hiển thị trong popup."""
        return [t for t in texts if not self.is_visible(locator_fn(t))]


class ProductCreateModal(ProductForm):
    """Popup 'Tạo mới sản phẩm' mở ra sau khi chọn thuốc ở trang Thêm sản phẩm."""

    MODAL_TITLE = "Tạo mới sản phẩm"
    ID_PREFIX = "modal_product_detail_"


class ProductDetailModal(ProductForm):
    """Popup 'Chi tiết thuốc' mở ra khi bấm vào 1 sản phẩm ở trang Danh mục.
    Mặc định chỉ xem; bấm 'Sửa' để mở khoá các ô."""

    MODAL_TITLE = "Chi tiết thuốc"
    ID_PREFIX = "product_detail_"

    TABS = ("Thông tin cơ bản", "Thông tin nâng cao", "Lịch sử giá bán")
    FIELD_LABELS = (
        "Mã sản phẩm", "Tên sản phẩm", "Hàm lượng", "Hoạt chất",
        "Quy cách đóng gói", "Số đăng kí", "Hãng sản xuất",
        "Ngành hàng", "Phân nhóm", "Bào chế", "Mã vạch",
        "Mã dược quốc gia", "Thuế VAT %", "Công dụng",
    )
    UNIT_HEADERS = (
        "Loại đơn vị", "Đơn vị", "Giá trị quy đổi",
        "Giá nhập", "Giá bán", "Cảnh báo tồn kho",
    )
    BUTTONS = ("Xóa", "Hủy bỏ", "Sửa")

    @property
    def ACTIVE_TAB(self):
        return (By.XPATH, self.ROOT + "//div[contains(@class,'ant-tabs-tab-active')]")

    def tab(self, name):
        return (By.XPATH, self.ROOT + f"//div[@role='tab' and normalize-space(.)='{name}']")

    def label(self, text):
        return (By.XPATH, self.ROOT + f"//label[normalize-space(.)='{text}']")

    def unit_header(self, text):
        return (By.XPATH, self.ROOT + f"//th[normalize-space(.)='{text}']")

    def active_tab(self):
        return self.get_text(self.ACTIVE_TAB).strip()

    def product_code(self):
        return self.value("code")

    def product_name(self):
        return self.value("name")

    def start_edit(self):
        self.click_button("Sửa")
        self.wait.until(lambda d: self.is_editable("concentration"))

    def delete(self):
        """Bấm Xóa > Xác nhận. Trả về câu hỏi trong hộp xác nhận."""
        self.click_button("Xóa")
        return self.confirm_dialog("Xác nhận")
