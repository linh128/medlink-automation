import pytest
from pages.login_page import LoginPage
from utils.data_reader import load_json
from config.config import MEDLINK_PASS_1, MEDLINK_PASS_2, MEDLINK_USER_1, MEDLINK_USER_2

invalid_logins = load_json("login_data.json")["invalid_logins"]
field_errors = load_json("login_data.json")["field_errors"]

#test các case success
def test_login_success1(driver):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.login(MEDLINK_USER_1, MEDLINK_PASS_1)

    assert login_page.is_login_successful(), f"URL hiện tại: {driver.current_url}"

def test_login_success2(driver):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.login(MEDLINK_USER_2, MEDLINK_PASS_2)

    assert login_page.is_login_successful(), f"URL hiện tại: {driver.current_url}"

#test các case login failed
@pytest.mark.parametrize(
    "case",
    invalid_logins,
    ids=[c["id"] for c in invalid_logins],
)
def test_login_invalid(driver, case):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.login(case["username"], case["password"])

    assert case["expected_error"] in login_page.get_error_message()

#test các case invalid format
@pytest.mark.parametrize(
    "case",
    field_errors,
    ids=[c["id"] for c in field_errors],
)
def test_login_field_errors(driver, case):
    login_page = LoginPage(driver)
    login_page.open_login_page()
    login_page.login(case["username"], case["password"])

    if case["field"] == "username":
        actual = login_page.get_username_error()
    else:
        actual = login_page.get_password_error()

    assert case["expected_error"] in actual