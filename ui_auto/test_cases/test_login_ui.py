"""登录页 UI 用例（POM 数据/动作分离）"""
import pytest

from pages.login_page import LoginPage

pytestmark = pytest.mark.ui


class TestLoginUI:
    @pytest.mark.parametrize("username,password,expect_text", [
        ("user123", "user123", "登录成功"),
        ("user123", "wrong_password", "登录失败"),
    ])
    def test_login(self, login_page: LoginPage, username, password, expect_text):
        login_page.login(username, password)
        login_page.expect_contains("login-msg", expect_text)
        if expect_text == "登录成功":
            assert "Token:" in login_page.token_hint
        else:
            assert login_page.token_hint == ""
