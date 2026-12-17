from pathlib import Path

import pytest
from selenium import webdriver

from config.config import BROWSER, MEDLINK_USER, MEDLINK_PASS
from pages.home_page import HomePage
from pages.login_page import LoginPage


# Thứ tự chạy theo luồng chính của Medlink. Test trong cùng 1 file giữ nguyên thứ tự
# trong file (vd test_invoice: tạo khách hàng rồi mới tạo hóa đơn).
# File test mới chưa có trong danh sách sẽ chạy sau cùng.
TEST_ORDER = (
    "test_login.py",          # 1. tất cả case đăng nhập
    "test_home.py",           # 2. trang chủ, tắt popup
    "test_menu.py",           # 3. truy cập được các mục menu / danh mục
    "test_product_crud.py",   # 4. thêm / sửa / xóa sản phẩm
    "test_stock_import.py",   # 5. nhập kho
    "test_invoice.py",        # 6. hóa đơn > tạo khách hàng, 7. hóa đơn > tạo hóa đơn
)


def pytest_collection_modifyitems(items):
    def rank(item):
        name = item.path.name
        return TEST_ORDER.index(name) if name in TEST_ORDER else len(TEST_ORDER)

    items.sort(key=rank)  # sort ổn định: giữ thứ tự gốc trong từng file


def pytest_addoption(parser):
    parser.addoption(
        "--headless", action="store_true", help="Chạy trình duyệt ở chế độ ẩn"
    )


def _create_driver(config):
    headless = config.getoption("--headless")

    if BROWSER == "chrome":
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        drv = webdriver.Chrome(options=options)
    elif BROWSER == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        drv = webdriver.Firefox(options=options)
    else:
        raise ValueError(f"Browser không hỗ trợ: {BROWSER}")

    if headless:
        # headless không có cửa sổ để maximize, nên đặt kích thước cố định
        drv.set_window_size(1920, 1080)
    else:
        drv.maximize_window()
    return drv


def _login(drv):
    """Đăng nhập, đóng popup, trả về HomePage."""
    login_page = LoginPage(drv)
    login_page.open_login_page()
    login_page.login(MEDLINK_USER, MEDLINK_PASS)
    assert login_page.is_login_successful(), f"URL hiện tại: {drv.current_url}"
    home_page = HomePage(drv)
    home_page.close_popups()
    return home_page


@pytest.fixture
def driver(request):
    drv = _create_driver(request.config)
    yield drv
    drv.quit()


@pytest.fixture(scope="module")
def module_driver(request):
    """1 trình duyệt dùng chung cho cả file test (cho các bước nối tiếp nhau)."""
    drv = _create_driver(request.config)
    yield drv
    drv.quit()


@pytest.fixture(scope="module")
def module_home(module_driver):
    """Đăng nhập 1 lần cho cả file test."""
    return _login(module_driver)


@pytest.fixture
def home(driver):
    """Đăng nhập sẵn, đóng popup, trả về HomePage."""
    return _login(driver)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver") or item.funcargs.get("module_driver")
        if drv:
            Path("screenshots").mkdir(exist_ok=True)
            drv.save_screenshot(f"screenshots/{item.name}.png")