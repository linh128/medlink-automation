from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class CategoryPage(BasePage):
    PATH = "/nhathuoc/sanpham/danhmuc"
    TITLE = (By.XPATH, "//*[normalize-space(text())='Danh mục sản phẩm']")
    TABLE_HEADER = (By.XPATH, "//*[normalize-space(text())='Mã sản phẩm']")