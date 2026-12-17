from api.base_client import BaseClient


class ProductsClient(BaseClient):
    LIST = "/pharmacy/product/list"
    DETAIL = "/pharmacy/product/detail"
    CREATE = "/pharmacy/product/create"
    UPDATE_INFO = "/pharmacy/product/update/info"
    DELETE = "/pharmacy/product/delete"

    def list(self, filters=None, page=1, size=20, **kwargs):
        # lọc drg_drug_cd / drug_name là so khớp "chứa", test phải tự lọc đúng mã
        return self.post(self.LIST, params={"page": page, "size": size}, json=filters or {}, **kwargs)

    def detail(self, drug_id, **kwargs):
        return self.get(self.DETAIL, params={"drug_id": drug_id}, **kwargs)

    def create(self, payload, **kwargs):
        return self.post(self.CREATE, json=payload, **kwargs)

    def update_info(self, payload, **kwargs):
        return self.put(self.UPDATE_INFO, json=payload, **kwargs)

    def delete_product(self, drug_id, **kwargs):
        # API xoá dùng GET: không retry để tránh gọi xoá lặp
        return self.get(self.DELETE, params={"drug_id": drug_id}, retry=False, **kwargs)
