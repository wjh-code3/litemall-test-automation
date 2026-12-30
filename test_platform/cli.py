"""从 pytest --alluredir 产出的 *-result.json 导入执行结果到平台数据库。"""
import argparse
import glob
import json
import os
from datetime import datetime

import db


def main():
    parser = argparse.ArgumentParser(description="导入 Allure 结果到测试平台")
    parser.add_argument("alluredir", help="Allure 原始结果目录")
    parser.add_argument("--project", default="api_auto_framework", help="项目名称")
    parser.add_argument("--batch", default="", help="批次标识（默认使用当前时间）")
    args = parser.parse_args()

    db.init_db()
    files = sorted(glob.glob(os.path.join(args.alluredir, "*-result.json")))
    if not files:
        print(f"未在 {args.alluredir} 找到 *-result.json")
        return 1

    results = []
    for path in files:
        try:
            with open(path, encoding="utf-8") as f:
                results.append(json.load(f))
        except (OSError, ValueError) as exc:
            print(f"跳过无法解析的文件 {path}: {exc}")

    batch = args.batch or datetime.now().strftime("%Y%m%d-%H%M%S")
    count = db.insert_results(results, args.project, batch)
    print(f"已导入 {count} 条执行结果（project={args.project}, batch={batch}）")
    print("启动看板: python main.py  然后访问 http://127.0.0.1:8100")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
