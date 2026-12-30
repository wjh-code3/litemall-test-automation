"""litemall MCP Server（Python + stdio，JSON-RPC 2.0）。

暴露 3 个工具：search_product / add_to_cart / get_cart。
所有日志输出到 stderr，stdout 仅承载协议消息。
"""
import json
import sys
import traceback

import litemall_client as client

SERVER_NAME = "litemall-mcp"
SERVER_VERSION = "1.0.0"

TOOLS = [
    {
        "name": "search_product",
        "description": "按关键词搜索 litemall 在售商品，返回 goodsId、名称和价格，供后续加购使用",
        "inputSchema": {
            "type": "object",
            "properties": {
                "keyword": {"type": "string", "description": "商品搜索关键词，如“毛巾”“四件套”"},
                "limit": {"type": "integer", "description": "最多返回条数，默认 5", "default": 5},
            },
            "required": ["keyword"],
        },
    },
    {
        "name": "add_to_cart",
        "description": "将指定商品加入当前测试账号的购物车；未传 productId 时自动查询默认规格",
        "inputSchema": {
            "type": "object",
            "properties": {
                "goodsId": {"type": "integer", "description": "商品 ID，来自 search_product 的 goodsId"},
                "number": {"type": "integer", "description": "加购数量，默认 1", "default": 1},
                "productId": {"type": "integer", "description": "规格 ID，可选；不传则自动从商品详情获取"},
            },
            "required": ["goodsId"],
        },
    },
    {
        "name": "get_cart",
        "description": "查询当前测试账号的购物车明细与商品合计数量",
        "inputSchema": {"type": "object", "properties": {}},
    },
]

DISPATCH = {
    "search_product": lambda a: client.search_product(a["keyword"], int(a.get("limit", 5))),
    "add_to_cart": lambda a: client.add_to_cart(
        int(a["goodsId"]), int(a.get("number", 1)),
        None if a.get("productId") is None else int(a["productId"]),
    ),
    "get_cart": lambda a: client.get_cart(),
}


def handle(message):
    req_id = message.get("id")
    if req_id is None:
        return None
    method = message.get("method")
    params = message.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {
                "protocolVersion": params.get("protocolVersion") or "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name not in DISPATCH:
                raise ValueError(f"未知工具: {name}")
            result = DISPATCH[name](args)
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}],
                    "isError": False,
                },
            }
        except Exception as exc:
            print(traceback.format_exc(), file=sys.stderr)
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"工具 {name} 执行失败: {exc}"}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0", "id": req_id,
        "error": {"code": -32601, "message": f"不支持的方法: {method}"},
    }


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            message = json.loads(raw)
        except ValueError as exc:
            print(f"忽略非法 JSON 输入: {exc}", file=sys.stderr)
            continue
        response = handle(message)
        if response is not None:
            sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
