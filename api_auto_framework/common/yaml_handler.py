import os
import yaml
from config.setting import BASE_DIR

class YamlHandler:

    @staticmethod
    def read_yaml(file_path):
        absolute_path = os.path.join(BASE_DIR, "data", file_path)

        try:
            with open(absolute_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                return data
        except FileNotFoundError:
            print(f"框架未找到指定的测试数据文件: {absolute_path}")
            raise
        except Exception as e:
            print(f"解析YAML文件时发送未知异常:{e}")
            raise

if __name__ == '__main__':
    print("====== 正在测试数据层YamlHandler ======")
    res_data = YamlHandler.read_yaml("search_data.yaml")
    print(f"解析出来的python数据结构为:\n{res_data}")

    print(f"第一条用例的测试点: {res_data[0]['test_name']}")