from pathlib import Path

import pytest
from selenium import webdriver

from config.config import BROWSER


def pytest_addoption(parser):
    parser.addoption(
        "--headless", action="store_true", help="Chạy trình duyệt ở chế độ ẩn"
    )


@pytest.fixture
def driver(request):
    headless = request.config.getoption("--headless")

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

    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv:
            Path("screenshots").mkdir(exist_ok=True)
            drv.save_screenshot(f"screenshots/{item.name}.png")