import pytest


@pytest.fixture(scope="function")
def db_conn():
    """模拟数据库连接（不触碰真实数据库），用于演示 fixture 的前后置执行顺序"""
    print("---> [前置] 初始化模拟数据库连接与测试数据")
    data = {
        "status": "connected"
    }
    yield data
    print("---> [后置] 释放模拟连接，清理测试数据")


def test_insert_data(db_conn):
    print("正在执行：用例1-向数据库插入测试数据...")
    assert db_conn["status"] == "connected"
    print("用例1执行完毕！")
