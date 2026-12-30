"""UI 自动化夹具：本地前台服务、浏览器、页面对象与后端购物车清理。"""
import os
import socket
import subprocess
import sys
import time

import pytest
import requests
from playwright.sync_api import sync_playwright

from pages.cart_page import CartPage
from pages.login_page import LoginPage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.getenv("TEST_BASE_URL", "http://127.0.0.1:8081").rstrip("/")
UI_PORT = int(os.getenv("UI_PORT", "8099"))
UI_URL = os.getenv("UI_BASE_URL", f"http://127.0.0.1:{UI_PORT}")


def _port_open(host: str, port: int) -> bool:
    with socket.socket() as sock:
        sock.settimeout(1)
        try:
            sock.connect((host, port))
            return True
        except OSError:
            return False


@pytest.fixture(scope="session")
def require_backend():
    """商城后端 8081 不可达时 skip，避免前端用例产生误导性失败"""
    if not _port_open("127.0.0.1", 8081):
        pytest.skip("本地商城后端 8081 未启动，跳过 UI 用例")
    return BACKEND


@pytest.fixture(scope="session")
def ui_server(require_backend):
    """启动前台静态+代理服务；若端口已被占用则复用已运行实例"""
    if _port_open("127.0.0.1", UI_PORT):
        yield UI_URL
        return

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "server:app",
         "--host", "127.0.0.1", "--port", str(UI_PORT)],
        cwd=BASE_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for _ in range(50):
        if _port_open("127.0.0.1", UI_PORT):
            break
        time.sleep(0.2)
    else:
        proc.terminate()
        pytest.fail("前台服务启动失败")

    yield UI_URL
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()


@pytest.fixture(scope="function")
def page(ui_server):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        yield page
        context.close()
        browser.close()


@pytest.fixture(scope="function")
def login_page(page):
    return LoginPage(page)


@pytest.fixture(scope="function")
def cart_page(page):
    return CartPage(page)


@pytest.fixture(scope="function")
def logged_in_page(login_page):
    login_page.login("user123", "user123")
    login_page.expect_contains("login-msg", "登录成功")
    return login_page.page


@pytest.fixture(scope="function")
def clean_backend_cart(ui_server):
    """后置清理：直接调用真实后端删除测试商品，避免购物车脏数据"""
    yield
    try:
        res = requests.post(
            f"{BACKEND}/wx/auth/login",
            json={"username": "user123", "password": "user123"},
            timeout=5,
        )
        token = (res.json().get("data") or {}).get("token")
        if token:
            requests.post(
                f"{BACKEND}/wx/cart/delete",
                json={"productIds": [11]},
                headers={"X-Litemall-Token": token},
                timeout=5,
            )
    except requests.RequestException:
        pass
