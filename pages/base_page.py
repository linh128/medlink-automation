import time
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