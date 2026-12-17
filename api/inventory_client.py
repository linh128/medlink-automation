from api.base_client import BaseClient


class InventoryClient(BaseClient):
    IMPORT = "/pharmacy/inventory/import"
    IMPORT_SEARCH = "/pharmacy/inventory/import/search"
    IMPORT_CANCEL = "/pharmacy/inventory/import/cancel"
    STOCK = "/pharmacy/inventory/product"

    def search_imports(self, filters=None, page=1, size=20, **kwargs):
        return self.post(self.IMPORT_SEARCH, params={"page": page, "size": size}, json=filters or {}, **kwargs)

    def create_import(self, payload, **kwargs):
        return self.post(self.IMPORT, json=payload, **kwargs)

    def cancel_import(self, import_id, **kwargs):
        # API huỷ dùng GET: không retry
        return self.get(self.IMPORT_CANCEL, params={"import_id": import_id}, retry=False, **kwargs)

    def stock(self, filters=None, page=1, size=20, **kwargs):
        """Tồn kho theo lô (mỗi dòng có inv_id, lot, quantity theo đơn vị cơ bản)."""
        return self.post(self.STOCK, params={"page": page, "size": size}, json=filters or {}, **kwargs)
