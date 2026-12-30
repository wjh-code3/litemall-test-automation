from config.setting import ENV_CONFIG, CURRENT_ENV

class ConfigLoader:
    """企业级全局配置加载器"""
    @staticmethod
    def get_base_url():
        """动态获取当前环境的接口基础域名"""
        return ENV_CONFIG[CURRENT_ENV]["base_url"]

    @staticmethod
    def get_db_config():
        """动态获取当前环境的数据库配置"""
        # 返回对应环境的整个数据库字典
        return {
            "host": ENV_CONFIG[CURRENT_ENV]["db_host"],
            "port": ENV_CONFIG[CURRENT_ENV]["db_port"],
            "user": ENV_CONFIG[CURRENT_ENV]["db_user"],
            "password": ENV_CONFIG[CURRENT_ENV]["db_pass"],
            "database": ENV_CONFIG[CURRENT_ENV]["db_name"],
            "charset": "utf8mb4"
        }
# 调试代码：如果是直接运行当前文件，打印测试一下
if __name__ == '__main__':
    print("====== 正在验证配置读取工具 ======")
    print(f"当前激活环境的域名: {ConfigLoader.get_base_url()}")
    print(f"当前激活环境的数据库配置: {ConfigLoader.get_db_config()}")