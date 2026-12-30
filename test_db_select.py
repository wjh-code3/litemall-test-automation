import pytest
import pymysql
from common.config_loader import ConfigLoader


@pytest.fixture(scope="function")
def db_conn():
    """建立真实数据库连接；未配置密码或服务不可用时跳过用例"""
    config = ConfigLoader.get_db_config()
    if not config["password"]:
        pytest.skip("未配置 TEST_DB_PASS，跳过真实数据库查询用例")
    try:
        connection = pymysql.connect(**config)
    except pymysql.MySQLError as exc:
        pytest.skip(f"MySQL 服务不可用，跳过真实数据库查询用例: {exc}")

    try:
        yield connection
    finally:
        connection.close()


@pytest.mark.local_service
def test_query_user_active(db_conn):
    with db_conn.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute("SELECT is_active FROM users WHERE name = %s", ("test_user",))
        result = cursor.fetchone()
        print(result)
        assert result is not None, "未查询到测试用户 test_user"
        assert "is_active" in result


if __name__ == "__main__":
    connection = pymysql.connect(**ConfigLoader.get_db_config())
    try:
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT is_active FROM users WHERE name = %s", ("test_user",))
            print(cursor.fetchone())
    finally:
        connection.close()
