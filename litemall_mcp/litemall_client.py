"""litemall 商城 API 与数据库访问封装（供 MCP 工具调用）。"""
import os

import pymysql
import requests

BASE_URL = os.getenv("LITEMALL_BASE_URL", "http://127.0.0.1:8081").rstrip("/")
USERNAME = os.getenv("LITEMALL_USER", "user123")
PASSWORD = os.getenv("LITEMALL_PASSWORD", "user123")
# 使用独立的 LITEMALL_DB_* 命名空间，避免与 pytest 的 TEST_DB_* 环境变量串扰
DB_CONFIG = {
    "host": os.getenv("LITEMALL_DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("LITEMALL_DB_PORT", "3306")),
    "user": os.getenv("LITEMALL_DB_USER", "root"),
    "password": os.getenv("LITEMALL_DB_PASS", ""),
    "database": os.getenv("LITEMALL_DB_NAME", "litemall"),
    "charset": "utf8mb4",
}

_TOKEN = None


def _request(method, path, **kwargs):
    url = BASE_URL + "/" + path.lstrip("/")
    kwargs.setdefault("timeout", 10)
    resp = requests.request(method, url, **kwargs)
    resp.raise_for_status()
    body = resp.json()
    if body.get("errno") != 0:
        raise RuntimeError(f"litemall 业务失败: errno={body.get('errno')}, errmsg={body.get('errmsg')}")
    return body.get("data")


def get_token(force_refresh=False):
    global _TOKEN
    if _TOKEN and not force_refresh:
        return _TOKEN
    data = _request("POST", "/wx/auth/login", json={"username": USERNAME, "password": PASSWORD})
    if not data or not data.get("token"):
        raise RuntimeError("登录响应缺少 data.token")
    _TOKEN = data["token"]
    return _TOKEN


def search_product(keyword, limit=5):
    """按关键词搜索在售商品，返回 goodsId / name / retailPrice 摘要。"""
    data = _request("GET", "/wx/goods/list",
                    params={"keyword": keyword, "page": 1, "limit": limit}) or {}
    items = []
    for goods in data.get("list", [])[:limit]:
        items.append({
            "goodsId": goods.get("id"),
            "name": goods.get("name"),
            "retailPrice": goods.get("retailPrice"),
        })
    return {"keyword": keyword, "count": len(items), "items": items}


def add_to_cart(goods_id, number=1, product_id=None):
    """将商品加入购物车；未传 productId 时自动从商品详情取第一个规格。"""
    if product_id is None:
        detail = _request("GET", "/wx/goods/detail", params={"id": goods_id}) or {}
        products = detail.get("productList") or []
        if not products:
            raise RuntimeError(f"商品 {goods_id} 没有可用规格 productList")
        product_id = products[0]["id"]
    headers = {"X-Litemall-Token": get_token()}
    try:
        data = _request("POST", "/wx/cart/add", headers=headers,
                        json={"goodsId": goods_id, "productId": product_id, "number": number})
    except RuntimeError:
        headers = {"X-Litemall-Token": get_token(force_refresh=True)}
        data = _request("POST", "/wx/cart/add", headers=headers,
                        json={"goodsId": goods_id, "productId": product_id, "number": number})
    return {"goodsId": goods_id, "productId": product_id, "number": number, "cartGoodsCount": data}


def get_cart():
    """查询当前登录用户的购物车明细与合计。"""
    data = _request("GET", "/wx/cart/index", headers={"X-Litemall-Token": get_token()}) or {}
    cart_list = [{
        "id": row.get("id"),
        "goodsId": row.get("goodsId"),
        "productId": row.get("productId"),
        "number": row.get("number"),
        "price": float(row.get("price") or 0),
        "checked": row.get("checked"),
    } for row in data.get("cartList", [])]
    total = data.get("cartTotal") or {}
    return {"cartList": cart_list, "goodsCount": total.get("goodsCount", 0),
            "goodsAmount": float(total.get("goodsAmount") or 0)}


def query_cart_rows_from_db(goods_id=None, user_id=None):
    """直接查询 litemall_cart 表有效记录，用于端到端 DB 断言。"""
    sql = "SELECT id, user_id, goods_id, product_id, number, price, deleted FROM litemall_cart WHERE deleted=0"
    params = []
    if goods_id is not None:
        sql += " AND goods_id=%s"
        params.append(goods_id)
    if user_id is not None:
        sql += " AND user_id=%s"
        params.append(user_id)
    sql += " ORDER BY id DESC"
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()
