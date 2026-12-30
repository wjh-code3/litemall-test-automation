---
name: litemall-mcp-e2e
description: 使用 litemall MCP 工具完成「搜索商品 → 加购 → 查购物车 → 查 DB 确认记录存在」端到端任务的执行规范与断言标准
---

# litemall 端到端自动化任务规范

## 适用范围

被测系统为本地 litemall 商城（API `http://127.0.0.1:8081`，MySQL `litemall` 库）。可用 MCP 工具仅 3 个：`search_product`、`add_to_cart`、`get_cart`。

## 执行规范（严格按顺序）

1. **前置检查**：确认 8081 与 3306 可连接；若服务不可用，立即停止并报告环境阻塞，不要用 mock 数据代替。
2. **搜索**：调用 `search_product(keyword, limit=3)`，从返回 `items` 中取第一个 `goodsId`，记录 `name` 与 `retailPrice`。
3. **加购**：调用 `add_to_cart(goodsId, number=N)`（未指定时 `N=2`），记录返回的 `productId` 与 `cartGoodsCount`。不要跳过 `productId` 的记录。
4. **接口复核**：调用 `get_cart()`，在 `cartList` 中按 `(goodsId, productId)` 定位刚才加购的记录。
5. **DB 确认**：用只读查询核对 `litemall_cart` 表有效记录（`deleted=0`），禁止仅凭接口返回就宣称 DB 已落库。
6. **清理**：验证通过后调用 `/wx/cart/delete`（`{"productIds": [productId]}`）或执行等价逻辑删除，避免脏数据影响后续任务；失败时在报告中显式提示残留记录。

## 断言标准

| 阶段 | 断言项 | 通过标准 |
|---|---|---|
| `search_product` | 结果非空 | `count >= 1` 且 `items[0].goodsId` 为正整数 |
| `add_to_cart` | 业务成功 | 无 `isError`，`productId > 0`，`cartGoodsCount >= N` |
| `get_cart` | 购物车一致 | `cartList` 中存在 `(goodsId, productId)` 记录，且 `number == N` |
| `get_cart` | 合计校验 | `goodsCount >= N`（若购物车原本为空则等于 `N`） |
| MySQL | 记录存在 | `SELECT id, user_id, goods_id, product_id, number, price FROM litemall_cart WHERE user_id=1 AND goods_id=<goodsId> AND product_id=<productId> AND deleted=0` 至少返回 1 行 |
| MySQL | 数量与价格 | 返回行 `number == N` 且 `price > 0` |

任一断言失败即判定任务失败：停止后续步骤，输出失败阶段、实际值与期望值，不得静默重试或改写预期。

## 失败处理

- 工具返回 `isError: true`：先检查 8081 服务与登录账号可用性，不要重复加购造成数量翻倍。
- DB 无记录或 `number` 不符：报告接口与数据库不一致，作为疑似缺陷记录。
- 登录过期：调用方无需处理，客户端会自动刷新 token 后重试一次。

## 参考命令

```powershell
# 端到端本地验证（真实 stdio 调用 + DB 断言 + 清理）
.\.venv\Scripts\python.exe litemall_mcp\verify_e2e.py 毛巾

# DB 断言参考 SQL（user_id=1 对应测试账号 user123，在项目根目录执行）
& "D:\MySQL\mysql-8.4.9-winx64\bin\mysql.exe" -h 127.0.0.1 -P 3306 -u root litemall -e "SELECT id,goods_id,product_id,number,price,deleted FROM litemall_cart WHERE user_id=1 AND goods_id=<goodsId> AND deleted=0;"
```
