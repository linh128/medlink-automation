"""Đăng nhập OAuth2 và kiểm soát truy cập."""
from api.auth_client import AuthClient
from api.products_client import ProductsClient
from config.config import MEDLINK_PASS, MEDLINK_USER
from utils.random_data import random_code
from utils.schema_validator import validate_schema


def test_login_returns_bearer_token(client_credentials):
    response = AuthClient().login(MEDLINK_USER, MEDLINK_PASS, *client_credentials)

    assert response.status_code == 200
    body = response.json()
    validate_schema(body, "token")
    assert body["token_type"].lower() == "bearer"


def test_login_wrong_password_is_rejected(client_credentials):
    response = AuthClient().login(MEDLINK_USER, "QA-sai-" + random_code(), *client_credentials)

    assert 400 <= response.status_code < 500, f"HTTP {response.status_code}"
    assert "access_token" not in response.text


def test_login_wrong_client_is_rejected():
    response = AuthClient().login(MEDLINK_USER, MEDLINK_PASS, "qa-client", "qa-secret")

    assert response.status_code == 401
    assert "access_token" not in response.text


def test_account_info_matches_schema(token):
    response = AuthClient(token).account_info()

    assert response.status_code == 200
    validate_schema(response.json(), "account_info")


def test_request_without_token_returns_401():
    response = ProductsClient().list(size=1)

    assert response.status_code == 401


def test_request_with_invalid_token_returns_401():
    response = ProductsClient(token="qa.invalid.token").list(size=1)

    assert response.status_code == 401
