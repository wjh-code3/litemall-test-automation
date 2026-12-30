# run.py
import argparse
import os
import subprocess
import sys
import pytest

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORT_DIR = os.path.join(BASE_DIR, "report_data")


def main():
    parser = argparse.ArgumentParser(description="API 自动化测试入口")
    parser.add_argument("--clean", action="store_true", help="运行前清空 Allure 历史结果")
    parser.add_argument("--serve", action="store_true", help="运行后阻塞拉起 Allure 网页报告")
    args = parser.parse_args()

    pytest_args = [
        "-s",
        "test_cases/",
        f"--alluredir={REPORT_DIR}"
    ]
    if args.clean:
        pytest_args.append("--clean-alluredir")

    exit_code = pytest.main(pytest_args)
    print(f"\n用例执行结束，pytest 退出码: {exit_code}")

    if args.serve:
        try:
            print("正在拉起 Allure 网页报告（按 Ctrl+C 退出）...")
            subprocess.run(["allure", "serve", REPORT_DIR], check=True)
        except FileNotFoundError:
            print("未找到 allure 命令，请先安装 Allure 命令行工具并加入 PATH")
        except subprocess.CalledProcessError as exc:
            print(f"Allure 报告启动失败，返回码: {exc.returncode}")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
