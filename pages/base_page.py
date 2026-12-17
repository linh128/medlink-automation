import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config.config import BASE_URL, TIMEOUT, TYPE_DELAY
from selenium.common.exceptions import TimeoutException

class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, TIMEOUT)

    def open(self, path=""):
        self.driver.get(BASE_URL + path)

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text, delay=TYPE_DELAY):
        element = self.find(locator)
        # clear() của Selenium không báo cho React/Ant Design biết,
        # nên xóa bằng phím để form nhận được thay đổi
        element.send_keys(Keys.CONTROL, "a")
        element.send_keys(Keys.DELETE)
        for char in text:
            element.send_keys(char)
            time.sleep(delay)

    def get_text(self, locator):
        return self.find(locator).text

    def is_visible(self, locator):
        try:
            self.find(locator)
            return True
        except Exception:
            return False

    def wait_url_contains(self, text):
        try:
            self.wait.until(EC.url_contains(text))
            return True
        except TimeoutException:
            return False

    # ---------- tiện ích cho Ant Design ----------
    DROPDOWN_OPTIONS = (By.CSS_SELECTOR, "li.ant-select-dropdown-menu-item")
    NOTIFICATION = (By.CSS_SELECTOR, ".ant-notification-notice")
    CONFIRM_DIALOG = (By.CSS_SELECTOR, ".ant-modal-confirm")

    def type_into(self, element, text, delay=TYPE_DELAY):
        """Giống type() nhưng nhận sẵn element (dùng cho ô không có id)."""
        element.send_keys(Keys.CONTROL, "a")
        element.send_keys(Keys.DELETE)
        for char in str(text):
            element.send_keys(char)
            time.sleep(delay)

    def visible_options(self):
        return [o for o in self.driver.find_elements(*self.DROPDOWN_OPTIONS) if o.is_displayed()]

    def choose_option(self, select_element, text):
        """Mở dropdown (ant-select) và chọn mục có chữ bằng text, hoặc bắt đầu bằng
        text (cho các mục chữ dài như tên phân nhóm)."""
        select_element.click()

        def find_option(_):
            for o in self.visible_options():
                label = o.text.strip()
                if label == text or label.startswith(text):
                    return o
            return False

        option = self.wait.until(find_option)
        # danh sách dài thì mục cần chọn có thể nằm ngoài vùng nhìn thấy
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", option)
        option.click()
        # chờ dropdown đóng; mục bị xoá khỏi trang cũng tính là đã đóng
        self.wait.until(EC.invisibility_of_element(option))

    def notification_text(self):
        """Chờ thông báo góc phải trên hiện ra và trả về nội dung."""
        return self.find(self.NOTIFICATION).text

    def wait_notification(self, text):
        """Chờ có thông báo chứa text (có thể đang hiện nhiều thông báo cùng lúc).
        Trả về nội dung thông báo, không thấy thì trả về chữ của các thông báo đang hiện."""
        def find(_):
            for n in self.driver.find_elements(*self.NOTIFICATION):
                if n.is_displayed() and text in n.text:
                    return n.text
            return False
        try:
            return self.wait.until(find)
        except TimeoutException:
            return " / ".join(
                n.text for n in self.driver.find_elements(*self.NOTIFICATION) if n.is_displayed()
            )

    def close_notifications(self):
        for n in self.driver.find_elements(By.CSS_SELECTOR, ".ant-notification-notice-close"):
            if n.is_displayed():
                n.click()

    def confirm_dialog(self, button_text):
        """Bấm nút trong hộp xác nhận (ant-modal-confirm), trả về câu hỏi của hộp."""
        dialog = self.find(self.CONFIRM_DIALOG)
        message = dialog.find_element(By.CSS_SELECTOR, ".ant-modal-confirm-body").text
        dialog.find_element(By.XPATH, f".//button[normalize-space(.)='{button_text}']").click()
        self.wait.until(EC.invisibility_of_element(dialog))
        return message

    def pick_date(self, picker_input, date_text):
        """Chọn ngày trên date picker (ant-calendar): bấm vào ô để mở lịch, gõ ngày
        dạng dd/mm/yyyy vào ô nhập của lịch rồi Enter. Ô gốc là readonly nên không gõ thẳng được."""
        picker_input.click()
        calendar_input = self.find((By.CSS_SELECTOR, ".ant-calendar-picker-container .ant-calendar-input"))
        self.type_into(calendar_input, date_text, delay=0.03)
        calendar_input.send_keys(Keys.ENTER)
        self.wait.until(EC.invisibility_of_element(calendar_input))

