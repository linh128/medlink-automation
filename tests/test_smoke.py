from config.config import BASE_URL


def test_open_site(driver):
    driver.get(BASE_URL)
    assert "Phần mềm quản lý nhà thuốc" in driver.title