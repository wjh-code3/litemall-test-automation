# test_cases/test_cart_api.py 购物车加购正向/负向数据驱动
import pytest
import allure

from common.base_request import BaseRequest
from common.yaml_handler import YamlHandler


@allure.epic("大商城容器化全链路回归")
@allure.feature("私有鉴权：购物车核心业务流")
class TestCartModule:

    @pytest.mark.local_service
    @pytest.mark.parametrize("case_info", YamlHandler.read_yaml("cart_data.yaml"))
    def test_add_to_cart(self, case_info, clean_cart):
        allure.dynamic.title(case_info["test_name"])
        print(f" 防御性Debug - 请求头: X-Litemall-Token={clean_cart['X-Litemall-Token'][:20]}...")

        res = BaseRequest.send_request(
            method="POST",
            url="/wx/cart/add",
            json=case_info["payload"],
            headers=clean_cart
        )
        assert res.status_code == 200, f"网关层报错: {res.text}"
        body = res.json()

        if case_info["expect_success"]:
            assert body.get("errno") == 0, f"加购预期成功，实际: {body}"
            assert isinstance(body.get("data"), int), "加购成功应返回购物车商品总数"
        else:
            assert body.get("errno") != 0, f"加购预期被拒绝，实际: {body}"

    @pytest.mark.local_service
    @allure.story("鉴权拦截")
    @allure.title("未携带 Token 加购-预期被拒绝")
    def test_add_to_cart_without_token(self, require_litemall):
        res = BaseRequest.send_request(
            method="POST",
            url="/wx/cart/add",
            json={"goodsId": 1116011, "number": 1, "productId": 11}
        )
        assert res.status_code == 200
        body = res.json()
        assert body.get("errno") != 0, "未登录加购应被拒绝"
