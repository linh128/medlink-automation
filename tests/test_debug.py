import time
import unicodedata
from pages.login_page import LoginPage
from config.config import MEDLINK_PASS_2, MEDLINK_USER_2


def test_debug(driver):
    page = LoginPage(driver)
    page.open_login_page()
    page.login(MEDLINK_USER_2, MEDLINK_PASS_2)
    time.sleep(6)

    title = driver.title
    print("URL:", driver.current_url)
    print("TITLE:", repr(title))
    print("Chứa 'Tổng quan' (so sánh thẳng):", "Tổng quan" in title)
    print(
        "Chứa 'Tổng quan' (sau khi chuẩn hóa Unicode):",
        unicodedata.normalize("NFC", "Tổng quan") in unicodedata.normalize("NFC", title),
    )