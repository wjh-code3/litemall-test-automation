"""购物车加购 UI 用例：正向、数量边界与未登录拦截"""
import pytest

from pages.cart_page import CartPage

pytestmark = pytest.mark.ui


class TestCartUI:
    def test_add_to_cart_success(self, clean_backend_cart, logged_in_page, cart_page: CartPage):
        cart_page.add_to_cart(1116011, 11, 1)
        cart_page.expect_contains("cart-msg", "加购成功")
        assert "购物车商品总数:" in cart_page.count_text

    def test_add_to_cart_zero(self, clean_backend_cart, logged_in_page, cart_page: CartPage):
        cart_page.add_to_cart(1116011, 11, 0)
        cart_page.expect_contains("cart-msg", "加购失败")

    def test_add_to_cart_without_login(self, clean_backend_cart, cart_page: CartPage):
        cart_page.add_to_cart(1116011, 11, 1)
        cart_page.expect_contains("cart-msg", "加购失败")
