import socket
from urllib.parse import urlparse

import pytest
import requests

from common.base_request import BaseRequest
from common.config_loader import ConfigLoader
from common.yaml_handler import YamlHandler


@pytest.fixture(scope="session")
def require_litemall():
    """检查本地商城服务是否可达；未启动时跳过依赖它的用例，不影响公网用例"""
    base_url = ConfigLoader.get_base_url()
    parsed = urlparse(base_url)
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    with socket.socket() as sock:
        sock.settimeout(1)
        try:
            sock.connect((parsed.hostname, port))
        except OSError as exc:
            pytest.skip(f"本地商城服务不可用 ({base_url})，跳过相关用例: {exc}")
    return base_url


@pytest.fixture(scope="session")
def login_token(require_litemall):
    """按需登录并获取 token，仅被需要鉴权的用例使用"""
    case = next(
        item for item in YamlHandler.read_yaml("litemall_login.yaml")
        if item.get("expect_success") is True
    )
    try:
        response = BaseRequest.send_request(
            method="POST",
            url="/wx/auth/login",
            json=case["payload"]
        )
    except requests.RequestException as exc:
        pytest.fail(f"登录请求发送失败: {exc}")

    try:
        body = response.json()
    except ValueError as exc:
        pytest.fail(f"登录响应不是合法 JSON: {exc}")

    if body.get("errno") != 0:
        pytest.fail(f"登录业务失败: errno={body.get('errno')}, errmsg={body.get('errmsg')}")

    token = (body.get("data") or {}).get("token")
    if not token:
        pytest.fail("登录响应中缺少 data.token")

    print(f"【动态 Token 获取成功】已存入 session fixture: {token[:20]}...")
    return token


@pytest.fixture(scope="session")
def auth_headers(login_token):
    """携带动态 token 的请求头"""
    return {
        "X-Litemall-Token": login_token,
        "Content-Type": "application/json"
    }


@pytest.fixture(scope="function")
def clean_cart(auth_headers):
    """用例后置清理：删除本次测试商品，避免脏数据影响后续用例"""
    yield auth_headers
    try:
        BaseRequest.send_request(
            method="POST",
            url="/wx/cart/delete",
            json={"productIds": [11]},
            headers=auth_headers
        )
    except requests.RequestException as exc:
        print(f"[警告] 购物车清理失败，请手动检查脏数据: {exc}")
