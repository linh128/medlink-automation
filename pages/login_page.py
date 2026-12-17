from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from pages.base_page import BasePage
from pages.home_page import HomePage


class LoginPage(BasePage):
    USERNAME_INPUT = (By.ID, "normal_login_username")
    PASSWORD_INPUT = (By.ID, "normal_login_password")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button.login-form-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "p.login-error")
    USERNAME_ERROR = (
        By.XPATH,
        "//input[@id='normal_login_username']"
        "/ancestor::div[contains(@class,'ant-form-item-control')][1]"
        "//div[contains(@class,'ant-form-explain')]",
    )
    PASSWORD_ERROR = (
        By.XPATH,
        "//input[@id='normal_login_password']"
        "/ancestor::div[contains(@class,'ant-form-item-control')][1]"
        "//div[contains(@class,'ant-form-explain')]",
    )
    SUCCESS_PATHS = ("/nhathuoc/tongquan", "/chi-nhanh")
    OVERVIEW_PATH = "/nhathuoc/tongquan"
    STORE_LIST_TITLE = (
        By.XPATH,
        "//*[normalize-space(text())='Danh sách các cửa hàng']",
    )

    def open_login_page(self):
        self.open()

    def login(self, username, password):
        self.type(self.USERNAME_INPUT, username)
        self.type(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)

    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)

    def is_login_successful(self):
        # Bước 1: chờ URL vào 1 trong 2 trang (logic OR)
        try:
            self.wait.until(
                lambda d: any(p in d.current_url for p in self.SUCCESS_PATHS)
            )
        except TimeoutException:
            return False

        # Bước 2: xác nhận nội dung theo đúng trang đang đứng
        if self.OVERVIEW_PATH in self.driver.current_url:
            return HomePage(self.driver).is_menu_visible("Tổng quan")
        return self.is_visible(self.STORE_LIST_TITLE)

    def get_username_error(self):
        return self.get_text(self.USERNAME_ERROR)

    def get_password_error(self):
        return self.get_text(self.PASSWORD_ERROR)