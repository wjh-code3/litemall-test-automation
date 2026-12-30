import requests
from common.config_loader import ConfigLoader

class BaseRequest:

    @classmethod
    def send_request(cls, method, url, **kwargs):
        # 👇 核心修复：智能路由识别
        if url.startswith("http://") or url.startswith("https://"):
            full_url = url  # 如果是绝对路径（如淘宝），直接用，别瞎拼
        else:
            # 如果是相对路径（如 /wx/auth/login），动态调用 get_base_url() 并归一化斜杠
            full_url = ConfigLoader.get_base_url().rstrip("/") + "/" + url.lstrip("/")

        if "timeout" not in kwargs:
            kwargs["timeout"] = 10

        print("\n" + "="*30 + " 发送请求 " + "="*30)
        print(f"【请求方式】:{method.upper()}")
        print(f"【请求地址】:{full_url}")
        if "json" in kwargs:
            print(f"【请求体（JSON）】:{kwargs['json']}")
        if "params" in kwargs:
            print(f"【请求体（Params）】:{kwargs['params']}")

        try:
            response = requests.request(method=method, url=full_url, **kwargs)

            print("_"*30 + " 收到响应 " + "_"*30)
            print(f"【HTTP 状态码】:{response.status_code}")
            try:
                print(f"【响应 JSON】  :{response.json()}")
            except Exception:
                # 如果不是 JSON（比如 503 网页），就直接打印原始的文本内容，绝不让框架崩溃
                print(f"【响应文本(非JSON)】: {response.text[:200]}... (只截取前200字)")
            print("="*68 + "\n")

            return response
        except Exception as e:
            print(f"请求发送失败，底层网络发生异常:{e}")
            raise e


if __name__ == '__main__':
    print("====== 正在测试二次封装的 BaseRequest ======")

    # 模拟调用淘宝接口，验证绝对路径不被拼接
    res = BaseRequest.send_request("GET", "https://suggest.taobao.com/sug", params={"code": "utf-8", "q": "phone"})

    assert res.status_code == 200
    print("🎉 BaseRequest 智能路由单体测试完美通过！")