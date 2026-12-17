"""Thêm / sửa / xóa sản phẩm trong Danh mục.

3 test chạy nối tiếp trên cùng 1 trình duyệt: thêm -> sửa -> xóa.
Sản phẩm test (mã trong product_data.json) được xóa trước khi chạy (nếu lần
trước bị dừng giữa chừng) và sau khi chạy, nên dữ liệu TEST không bị thay đổi.
"""
import pytest

from pages.category_page import CategoryPage
from utils.data_reader import load_json

DATA = load_json("product_data.json")
CODE = DATA["code"]


def delete_if_exists(page):
    page.open_page()
    if page.has_product(CODE):
        page.open_product(CODE).delete()
        page.wait.until(lambda d: not page.has_product(CODE))
        page.close_notifications()


@pytest.fixture(scope="module")
def category(module_home, module_driver):
    page = CategoryPage(module_driver)
    delete_if_exists(page)
    yield page
    delete_if_exists(page)


@pytest.fixture
def driver(module_driver):
    # để hook chụp màn hình khi lỗi tìm thấy trình duyệt
    return module_driver


def test_add_product(category, driver):
    category.open_page()
    assert not category.has_product(CODE), f"'{CODE}' đã có sẵn trước khi thêm"

    # 1. Thêm sản phẩm kinh doanh -> trang thêm sản phẩm
    add_page = category.open_add_page()
    assert add_page.is_loaded(), f"URL hiện tại: {driver.current_url}"

    # 2. Tìm thuốc, bấm vào kết quả -> popup 'Tạo mới sản phẩm'
    form = add_page.pick_drug(DATA["search"], DATA["registration_no"])
    assert form.is_open(), "Không mở được popup 'Tạo mới sản phẩm'"
    assert form.value("name") == DATA["name"]
    assert form.value("registration_no") == DATA["registration_no"]

    # 3. Mã sản phẩm, hàm lượng, hoạt chất
    form.fill("code", CODE)
    form.fill("concentration", DATA["concentration"])
    form.fill("active_ingredient", DATA["active_ingredient"])

    # 4. Ngành hàng, phân nhóm, bào chế
    form.choose("drug_kind", DATA["drug_kind"])
    form.choose("drug_group", DATA["drug_group"])
    form.choose("dosage_form", DATA["dosage_form"])
    assert form.selected("drug_kind") == DATA["drug_kind"]
    assert form.selected("drug_group").startswith(DATA["drug_group"])
    assert form.selected("dosage_form") == DATA["dosage_form"]

    # 5. Đơn vị Viên / Vỉ / Hộp, giá nhập, giá bán
    form.set_units(DATA["units"], DATA["stock_warning"])
    units = form.units()
    for got, want in zip(units, DATA["units"]):
        assert (got["unit"], got["conversion"], got["buy"], got["sell"]) == (
            want["unit"], want["conversion"], want["buy"], want["sell"]
        ), f"Sai dòng đơn vị: {got}"
    # cảnh báo tồn kho tự quy đổi theo đơn vị cơ bản
    assert [u["warning"] for u in units] == [
        DATA["stock_warning"] // u["conversion"] for u in DATA["units"]
    ]

    # 6. Đồng ý -> popup đóng -> Thêm sản phẩm (1) -> xác nhận Đồng ý
    form.click_button("Đồng ý")
    assert form.is_closed(), "Popup 'Tạo mới sản phẩm' không đóng"
    staged = add_page.staged_rows()
    assert len(staged) == 1 and DATA["name"] in staged[0], f"Danh sách chờ thêm: {staged}"
    assert add_page.submit_button_text() == "Thêm sản phẩm (1)"
    question = add_page.submit()
    assert "thêm thuốc mới" in question, f"Câu hỏi xác nhận: {question}"

    # 7. Về trang danh mục, có thông báo, sản phẩm xuất hiện
    assert category.wait_url_contains(CategoryPage.PATH), f"URL hiện tại: {driver.current_url}"
    assert "Thêm sản phẩm thành công" in category.notification_text()
    category.close_notifications()
    assert category.has_product(CODE), f"Không thấy '{CODE}' trong danh mục"
    assert category.row_values(CODE)[:3] == [CODE, DATA["name"], DATA["registration_no"]]

    # dữ liệu đã lưu đúng như đã nhập
    detail = category.open_product(CODE)
    assert detail.value("concentration") == DATA["concentration"]
    assert detail.value("active_ingredient") == DATA["active_ingredient"]
    assert detail.selected("drug_kind") == DATA["drug_kind"]
    assert detail.selected("dosage_form") == DATA["dosage_form"]
    assert [(u["unit"], u["conversion"], u["buy"], u["sell"]) for u in detail.units()] == [
        (u["unit"], u["conversion"], u["buy"], u["sell"]) for u in DATA["units"]
    ]
    detail.close()


def test_edit_product(category, driver):
    category.open_page()
    if not category.has_product(CODE):
        pytest.skip(f"Chưa có '{CODE}' (test thêm sản phẩm không chạy được)")

    edit = DATA["edit"]
    detail = category.open_product(CODE)
    assert not detail.is_editable("concentration"), "Chưa bấm Sửa mà đã sửa được"

    detail.start_edit()
    detail.fill("concentration", edit["concentration"])
    detail.set_unit_value(0, 2, edit["base_sell"])  # giá bán của đơn vị cơ bản
    detail.click_button("Đồng ý")

    assert "thành công" in category.notification_text().lower()
    category.close_notifications()

    # mở lại để chắc chắn đã lưu
    category.open_page()
    detail = category.open_product(CODE)
    assert detail.value("concentration") == edit["concentration"]
    assert detail.units()[0]["sell"] == edit["base_sell"]
    detail.close()


def test_delete_product(category, driver):
    category.open_page()
    if not category.has_product(CODE):
        pytest.skip(f"Chưa có '{CODE}' (test thêm sản phẩm không chạy được)")

    question = category.open_product(CODE).delete()
    assert "xoá sản phẩm này" in question, f"Câu hỏi xác nhận: {question}"
    assert "Xóa sản phẩm thành công" in category.notification_text()
    category.close_notifications()

    category.open_page()
    assert not category.has_product(CODE), f"'{CODE}' vẫn còn sau khi xóa"
