import allure


def login(username, password):
    """仅用于 Allure 报告演示的模拟登录逻辑"""
    return username == "user123" and password == "demo-pass"


@allure.epic("电商系统自动化测试项目")
@allure.feature("用户认证模块")
class TestLogin:

    @allure.story("登录成功场景")
    @allure.title("使用正确的账号密码登录-预期成功")
    def test_login_success(self):
        print("执行登录。。。")
        assert login("user123", "demo-pass") is True

    @allure.story("登录失败场景")
    @allure.title("使用错误的密码登录-预期失败并提示")
    def test_login_fail(self):
        print("执行登录。。。")
        assert login("user123", "wrong_password") is False


@allure.epic("电商系统自动化测试项目")
@allure.feature("购物车模块")
class TestCart:

    @allure.story("加购场景")
    @allure.title("商品首次加入购物车-预期数量为1")
    def test_add_to_cart(self):
        print("加购商品。。。")
        assert True
