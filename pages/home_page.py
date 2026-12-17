from selenium.common.exceptions import (
    ElementClickInterceptedException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from pages.base_page import BasePage


class HomePage(BasePage):
    POPUP_CLOSE_BUTTON = (By.CSS_SELECTOR, ".ant-modal-close-x")

    @staticmethod
    def menu_item(title):
        return (
            By.XPATH,
            f"//span[contains(@class,'sidebar-title') "
            f"and normalize-space(.)='{title}']",
        )

    @staticmethod
    def submenu_header(parent):
        return (
            By.XPATH,
            f"//span[contains(@class,'sidebar-title') "
            f"and normalize-space(.)='{parent}']"
            f"/ancestor::div[contains(@class,'ant-menu-submenu-title')][1]",
        )

    @staticmethod
    def submenu_item(parent, child):
        # tìm mục con nằm TRONG menu cha, tránh trùng tên với menu khác
        return (
            By.XPATH,
            f"//span[contains(@class,'sidebar-title') "
            f"and normalize-space(.)='{parent}']"
            f"/ancestor::li[contains(@class,'ant-menu-submenu')][1]"
            f"//span[contains(@class,'sidebar-title') "
            f"and normalize-space(.)='{child}']",
        )

    def open_submenu_item(self, parent, child):
        header = self.find(self.submenu_header(parent))
        # chỉ bấm mở khi menu cha đang đóng, bấm khi đang mở sẽ làm nó đóng lại
        if header.get_attribute("aria-expanded") != "true":
            header.click()
        by, xpath = self.submenu_item(parent, child)
        # bấm vào thẻ <a> bao quanh chữ, vì thẻ này mới nhận click
        self.click((by, xpath + "/ancestor::a[1]"))

    @staticmethod
    def selected_menu_item(title):
        # mục menu đang được chọn (highlight), tìm theo chữ hiển thị
        return (
            By.XPATH,
            f"//li[contains(@class,'ant-menu-item-selected')]"
            f"//span[contains(@class,'sidebar-title') "
            f"and normalize-space(.)='{title}']",
        )

    def is_menu_selected(self, title):
        return self.is_visible(self.selected_menu_item(title))

    def open_item(self, parent, item):
        """parent=None: mục đơn lẻ ở cấp ngoài cùng. Có parent: mục con của menu cha."""
        if parent:
            self.open_submenu_item(parent, item)
        else:
            # chỉ tìm trong các mục cấp ngoài cùng, bấm vào thẻ <a> bao quanh chữ
            self.click((
                By.XPATH,
                f"//ul[contains(@class,'ant-menu-root')]"
                f"/li[contains(@class,'ant-menu-item')]"
                f"//span[contains(@class,'sidebar-title') "
                f"and normalize-space(.)='{item}']/ancestor::a[1]",
            ))

    def open_menu(self, title):
        self.click(self.menu_item(title))

    def is_menu_visible(self, title):
        return self.is_visible(self.menu_item(title))

    def visible_close_buttons(self):
        return [
            e for e in self.driver.find_elements(*self.POPUP_CLOSE_BUTTON)
            if e.is_displayed()
        ]

    def close_popups(self, first_wait=5, next_wait=2, max_popups=5):
        """Đóng lần lượt mọi popup đang hiện. Trả về số popup đã đóng."""
        closed = 0
        wait_time = first_wait
        while closed < max_popups:
            # chờ có nút X hiện ra, không có thì dừng (popup không phải lúc nào cũng hiện)
            try:
                WebDriverWait(self.driver, wait_time).until(
                    lambda d: self.visible_close_buttons()
                )
            except TimeoutException:
                break

            # lấy nút cuối trong DOM (thường là popup nằm trên cùng)
            button = self.visible_close_buttons()[-1]
            try:
                button.click()
            except ElementClickInterceptedException:
                self.driver.execute_script("arguments[0].click();", button)

            # chờ chính popup này đóng hẳn rồi mới xét popup tiếp theo
            self.wait.until(EC.invisibility_of_element(button))
            closed += 1
            wait_time = next_wait
        return closed