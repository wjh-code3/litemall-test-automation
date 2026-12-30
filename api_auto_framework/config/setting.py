import os

# 获取当前项目的根目录绝对路径（非常核心，能保证你在任何目录下运行脚本，路径都不会错）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 统一管理测试环境与开发环境的配置；敏感信息从环境变量读取，不在源码中明文保存
ENV_CONFIG = {
    "test": {
        "base_url": os.getenv("TEST_BASE_URL", "http://localhost:8081"),
        "db_host": os.getenv("TEST_DB_HOST", "127.0.0.1"),
        "db_port": int(os.getenv("TEST_DB_PORT", "3306")),
        "db_user": os.getenv("TEST_DB_USER", "root"),
        "db_pass": os.getenv("TEST_DB_PASS", ""),
        "db_name": os.getenv("TEST_DB_NAME", "litemall")
    },
    "dev": {
        "base_url": os.getenv("DEV_BASE_URL", "http://dev.shop.com"),
        "db_host": os.getenv("DEV_DB_HOST", "192.168.1.50"),
        "db_port": int(os.getenv("DEV_DB_PORT", "3306")),
        "db_user": os.getenv("DEV_DB_USER", "dev_user"),
        "db_pass": os.getenv("DEV_DB_PASS", ""),
        "db_name": os.getenv("DEV_DB_NAME", "shop_dev_db")
    }
}

# 当前激活的环境：可通过环境变量 TEST_ENV 一键切换 test / dev
CURRENT_ENV = os.getenv("TEST_ENV", "test")
