"""购物车页 POM：封装加购、查询、清空等业务动作。"""
from .base_page import BasePage


class CartPage(BasePage):
    def add_to_cart(self, goods_id: int, product_id: int, number: int):
        self.goto()
        self.fill("goods-id", goods_id)
        self.fill("product-id", product_id)
        self.fill("number", number)
        self.click("add-btn")

    def query_cart(self):
        self.goto()
        self.click("query-btn")

    def clear_cart(self):
        self.goto()
        self.click("clear-btn")

    @property
    def message(self) -> str:
        return self.text("cart-msg")

    @property
    def count_text(self) -> str:
        return self.text("cart-count")
