"""POM 基类：统一封装页面跳转与基于 data-testid 的稳定定位。"""
import os

from playwright.sync_api import Page, expect

BASE_URL = os.getenv("UI_BASE_URL", "http://127.0.0.1:8099")


class BasePage:
    def __init__(self, page: Page, path: str = "/"):
        self.page = page
        self.url = BASE_URL.rstrip("/") + path

    def goto(self):
        self.page.goto(self.url, wait_until="domcontentloaded")

    def testid(self, name: str):
        return self.page.get_by_test_id(name)

    def fill(self, name: str, value):
        self.testid(name).fill(str(value))

    def click(self, name: str):
        self.testid(name).click()

    def text(self, name: str) -> str:
        return self.testid(name).inner_text()

    def expect_contains(self, name: str, expected: str, timeout: int = 5000):
        expect(self.testid(name)).to_contain_text(expected, timeout=timeout)
