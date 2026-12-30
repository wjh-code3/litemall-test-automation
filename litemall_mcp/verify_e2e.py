"""通过 stdio 协议真实调用 MCP Server，完成「搜索→加购→查购物车→查 DB」端到端验证。"""
import json
import os
import subprocess
import sys

import requests

import litemall_client as client

HERE = os.path.dirname(os.path.abspath(__file__))
KEYWORD = sys.argv[1] if len(sys.argv) > 1 else "毛巾"
QUANTITY = 2


class MCPStdioClient:
    def __init__(self):
        self.proc = subprocess.Popen(
            [sys.executable, os.path.join(HERE, "server.py")],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", cwd=HERE,
        )
        self.seq = 0

    def call(self, method, params=None):
        self.seq += 1
        msg = {"jsonrpc": "2.0", "id": self.seq, "method": method}
        if params is not None:
            msg["params"] = params
        self.proc.stdin.write(json.dumps(msg, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError("MCP Server 无响应: " + self.proc.stderr.read())
        return json.loads(line)

    def tool(self, name, arguments=None):
        resp = self.call("tools/call", {"name": name, "arguments": arguments or {}})
        result = resp["result"]
        text = result["content"][0]["text"]
        if result.get("isError"):
            raise RuntimeError(text)
        return json.loads(text)

    def close(self):
        self.proc.stdin.close()
        self.proc.terminate()
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def main():
    mcp = MCPStdioClient()
    cleanup_product_id = None
    try:
        init = mcp.call("initialize", {"protocolVersion": "2024-11-05"})["result"]
        print("initialize:", init["serverInfo"], init["protocolVersion"])
        tools = [t["name"] for t in mcp.call("tools/list")["result"]["tools"]]
        assert tools == ["search_product", "add_to_cart", "get_cart"], tools
        print("tools:", tools)

        searched = mcp.tool("search_product", {"keyword": KEYWORD, "limit": 3})
        print("search_product:", searched)
        assert searched["count"] >= 1, "搜索结果为空"
        goods_id = searched["items"][0]["goodsId"]

        added = mcp.tool("add_to_cart", {"goodsId": goods_id, "number": QUANTITY})
        print("add_to_cart:", added)
        assert added["cartGoodsCount"] >= QUANTITY
        cleanup_product_id = added["productId"]

        cart = mcp.tool("get_cart")
        print("get_cart:", cart)
        match = [r for r in cart["cartList"]
                 if r["goodsId"] == goods_id and r["productId"] == cleanup_product_id]
        assert match and match[0]["number"] == QUANTITY, "购物车接口未找到预期记录"

        rows = client.query_cart_rows_from_db(goods_id=goods_id, user_id=1)
        print("DB rows:", rows)
        assert any(r["product_id"] == cleanup_product_id and r["number"] == QUANTITY for r in rows), \
            "数据库中未找到对应购物车记录"
        print("E2E PASS: 搜索 -> 加购 -> 查购物车 -> DB 断言全部通过")
    finally:
        if cleanup_product_id is not None:
            try:
                requests.post(
                    client.BASE_URL + "/wx/cart/delete",
                    json={"productIds": [cleanup_product_id]},
                    headers={"X-Litemall-Token": client.get_token()},
                    timeout=5,
                )
            except Exception as exc:
                print("清理购物车失败:", exc, file=sys.stderr)
        mcp.close()


if __name__ == "__main__":
    main()
