"""Hàm tra cứu dùng chung cho test API (lọc lại kết quả vì API search so khớp kiểu 'chứa')."""


def find_stock_row(inventory, drug_id, lot):
    body = inventory.stock({"drug_id": drug_id}).json()
    return next((r for r in body["data"] if r["drug_id"] == drug_id and r["lot"] == lot), None)
