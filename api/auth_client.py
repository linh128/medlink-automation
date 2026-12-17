from api.base_client import BaseClient


class AuthClient(BaseClient):
    TOKEN = "/oauth/token"
    ACCOUNT_INFO = "/oauth/account/info"

    def login(self, username, password, client_id, client_secret, **kwargs):
        """OAuth2 password grant: form multipart + Basic auth bằng client id/secret
        (giống trang web). files=(None, giá trị) để requests gửi multipart không kèm file."""
        form = {"username": (None, username), "password": (None, password), "grant_type": (None, "password")}
        return self.post(self.TOKEN, files=form, auth=(client_id, client_secret), **kwargs)

    def account_info(self, **kwargs):
        return self.get(self.ACCOUNT_INFO, **kwargs)
