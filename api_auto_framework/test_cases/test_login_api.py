# test_cases/test_login_api.py 商城登录接口正向/负向数据驱动
import pytest
import allure

from common.base_request import BaseRequest
from common.yaml_handler import YamlHandler


@allure.epic("大商城容器化全链路回归")
@allure.feature("私有鉴权：账号登录")
class TestLoginModule:

    @pytest.mark.local_service
    @pytest.mark.parametrize("case_info", YamlHandler.read_yaml("litemall_login.yaml"))
    def test_login(self, case_info, require_litemall):
        allure.dynamic.title(case_info["test_name"])

        res = BaseRequest.send_request(
            method="POST",
            url="/wx/auth/login",
            json=case_info["payload"]
        )
        assert res.status_code == 200
        body = res.json()

        if case_info["expect_success"]:
            assert body.get("errno") == 0, f"登录预期成功，实际: {body}"
            assert (body.get("data") or {}).get("token"), "成功登录应返回 token"
        else:
            assert body.get("errno") != 0, f"登录预期失败，实际: {body}"
            assert body.get("errmsg"), "登录失败应返回错误提示"
