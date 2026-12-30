"""登录页 POM：只暴露业务动作与结果查询，不暴露定位器细节。"""
from .base_page import BasePage


class LoginPage(BasePage):
    def login(self, username: str, password: str):
        self.goto()
        self.fill("username", username)
        self.fill("password", password)
        self.click("login-btn")

    @property
    def message(self) -> str:
        return self.text("login-msg")

    @property
    def token_hint(self) -> str:
        return self.text("token-hint")
