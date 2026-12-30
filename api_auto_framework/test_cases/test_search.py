# test_cases/test_search.py (纯净淘宝搜索版，不依赖本地商城登录前置)
import pytest
import allure
from common.base_request import BaseRequest
from common.yaml_handler import YamlHandler


@allure.epic("外部公共接口回归")
@allure.feature("淘宝公开搜索联想词")
class TestSearchModule:

    @pytest.mark.parametrize("case_info", YamlHandler.read_yaml("search_data.yaml"))
    def test_taobao_search_suggest(self, case_info):
        allure.dynamic.title(case_info["test_name"])

        # 传入绝对的官方域名，确保它永远不会撞向你本地的 8081 端口
        res = BaseRequest.send_request(
            method="GET",
            url="https://suggest.taobao.com/sug",
            params={"code": "utf-8", "q": case_info["query_word"]}
        )

        assert res.status_code == case_info["expect_code"]
        body = res.json()
        assert "result" in body
        assert isinstance(body["result"], list) and len(body["result"]) > 0
