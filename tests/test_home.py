from pages.login_page import LoginPage
from pages.home_page import HomePage
from config.config import MEDLINK_PASS_2, MEDLINK_USER_2

EXPECTED_POPUPS = 3


def test_close_popups_on_overview(driver):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.login(MEDLINK_USER_2, MEDLINK_PASS_2)
    assert login_page.is_login_successful(), f"URL hiện tại: {driver.current_url}"

    home = HomePage(driver)
    closed = home.close_popups()

    assert closed == EXPECTED_POPUPS, (
        f"Đã đóng {closed} popup, mong đợi {EXPECTED_POPUPS}"
    )
    assert not home.visible_close_buttons(), "Vẫn còn popup trên màn hình"