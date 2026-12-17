"""Dựng payload cho API. Dữ liệu luôn là dữ liệu giả, mã/tên theo mẫu QA-<uuid8> để dễ nhận
ra và dọn. Định dạng ngày / trường bắt buộc lấy theo đúng những gì trang web gửi lên."""
import json
import uuid
from datetime import date, datetime, timedelta

from utils.random_data import random_code

# Đơn vị chuẩn của hệ thống (GET /pharmacy/product/units/standard)
UNIT_VIEN, UNIT_VI = 14, 2
WALK_IN_CUSTOMER_ID = 0  # khách vãng lai


def qa_name():
    return f"QA-{uuid.uuid4().hex[:8]}"


def qa_lot():
    return "QA" + random_code(6)


def _unit(unit_id, name, qty, import_price, price, is_base):
    return {
        "unit_id": unit_id, "unit_name": name, "parent_unit": UNIT_VIEN, "unit_qty": qty,
        "import_price": import_price, "price": price, "inv_qty_alarm": 0,
        "default_flg": 1 if is_base else 0,
        # thiếu status/active_flg ở đơn vị thì server trả 500 "Create new drugs fails!"
        "status": 1, "active_flg": 1,
    }


def product_payload(code=None, name=None, base_price=2000, base_import_price=1000, **fields):
    """Sản phẩm 2 đơn vị: Viên (cơ bản) và Vỉ = 12 viên."""
    code = code or qa_name()
    drug = {
        "drg_drug_cd": code, "drg_drug_name": name or code, "vat_percent": 0,
        "status": 1, "active_flg": 1, "concentration": "500mg", "active_ingredient": "QA ingredient",
        "drug_units": [
            _unit(UNIT_VIEN, "Viên", 1, base_import_price, base_price, True),
            _unit(UNIT_VI, "Vỉ", 12, base_import_price * 12, base_price * 12, False),
        ],
    }
    drug.update(fields)
    return {"new_drugs": [drug]}


def update_info_payload(product, **changes):
    """PUT update/info nhận cả object sản phẩm (không kèm đơn vị)."""
    body = {k: v for k, v in product.items() if k != "drug_units"}
    body.update(changes)
    return body


def base_unit(product):
    return next(u for u in product["drug_units"] if u["unit_qty"] == 1)


def import_payload(product, quantity=24, price=1000, lot=None, days_to_expire=365):
    """Phiếu 'Yêu cầu nhập kho' (ORD), trả tiền mặt, nhập theo đơn vị cơ bản."""
    total = quantity * price
    return {
        "info": {
            "import_type": "ORD", "pay_method": "CS",
            "process_date": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "amount": total, "amount_debt": 0, "amount_vat": 0, "discount_amount": 0,
            "provider_id": 0, "sync_flg": 0, "note": product["drg_drug_cd"],
        },
        "products": [{
            "drug_id": product["drug_id"], "drg_drug_cd": product["drg_drug_cd"],
            "drg_drug_name": product["drg_drug_name"], "lot": lot or qa_lot(),
            "quantity": quantity, "price": price, "total_amount": total,
            "unit_name": base_unit(product)["unit_name"],
            "exp_date": (date.today() + timedelta(days=days_to_expire)).strftime("%Y%m%d"),
            "vat_percent": 0, "discount_amount": 0, "drug_units": product["drug_units"],
        }],
    }


def invoice_payload(product, stock_row, quantity=1, **invoice_fields):
    """Hoá đơn bán lẻ tại quầy cho khách vãng lai, bán theo đơn vị cơ bản từ 1 lô tồn kho."""
    unit = base_unit(product)
    amount = quantity * unit["price"]
    invoice = {
        "invoice_type": 0, "invoice_source": "IN_STORE", "status": 2,
        "amount": amount, "amount_paid": amount, "current_pay": amount, "amount_debt": 0,
        "amount_vat": 0, "vat": 0, "discount_amount": 0, "discount_amount_inv": 0,
        "discount_type": "VNĐ", "fee_ship": 0, "currency": "VNĐ", "pay_method": "CS",
        # cột này lưu JSON: phải là chuỗi JSON hợp lệ, chuỗi rỗng làm server lỗi 500
        "pay_reference": json.dumps(""),
        "customer_id": WALK_IN_CUSTOMER_ID, "customer_code": "", "customer_name": "",
        "customer_phone_no": "", "customer_address": "",
        "ecoin_minus": 0, "ecoin_plus": 0, "ecoin_minus_amount": 0, "is_debit": False,
        "auto_release": False, "e_inv_supplier": None, "pos_vat_inv_original_code": None,
        "img_url": "", "note": product["drg_drug_cd"],
        "issue_datetime": datetime.now().astimezone().replace(microsecond=0).isoformat(),
    }
    invoice.update(invoice_fields)
    return {
        "invoice": invoice,
        "products": [{
            "inv_id": stock_row["inv_id"], "drug_id": product["drug_id"],
            "drg_drug_cd": product["drg_drug_cd"], "drg_drug_name": product["drg_drug_name"],
            "lot": stock_row["lot"], "quantity": quantity, "base_quantity": quantity,
            "price": unit["price"], "import_price": unit["import_price"], "wholesale_price": 0,
            "discount": 0, "discount_type": "VNĐ", "discount_unit": 0, "dosage": "",
            "drug_unit_id": unit["drug_unit_id"], "unit_id": unit["unit_id"],
            "unit_name": unit["unit_name"], "promotion_flg": 0, "listPromotion": [],
            "ecoin": 0, "ecoin_plus": 0,
        }],
        "promotion_requests": [],
    }
