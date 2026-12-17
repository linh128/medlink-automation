from api.base_client import BaseClient


class InvoicesClient(BaseClient):
    INVOICE = "/pharmacy/invoice"
    SEARCH = "/pharmacy/invoice/search"
    DELETE = "/pharmacy/invoice/delete"

    def search(self, filters=None, page=1, size=20, **kwargs):
        return self.post(self.SEARCH, params={"page": page, "size": size}, json=filters or {}, **kwargs)

    def create(self, payload, **kwargs):
        return self.post(self.INVOICE, json=payload, **kwargs)

    def delete_invoice(self, invoice_id, **kwargs):
        # API xoá (trả hàng) dùng GET: không retry
        return self.get(self.DELETE, params={"invoice_id": invoice_id}, retry=False, **kwargs)
