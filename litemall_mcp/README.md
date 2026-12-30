# litemall MCP Server（Python + stdio）

把本地 litemall 商城的「搜索商品 / 加入购物车 / 查询购物车」三个接口封装为标准 MCP 工具，供 Trae、Cline 等 AI 编程客户端调用，完成端到端自动化任务。

## 前置条件

> 以下命令均为 **Windows PowerShell** 写法，默认在项目根目录 `C:\Users\wjh30\PyCharmMiscProject\tests` 执行。

1. 本地商城后端已启动：`java -jar api_auto_framework\libs\litemall-wx-api-0.1.0-exec.jar --server.port=8081`
2. MySQL 已启动并导入 `litemall` 数据库（见根目录 `README.md`）
3. Python 依赖：`.\.venv\Scripts\pip.exe install -r litemall_mcp\requirements.txt`（`requests`、`PyMySQL`）

协议基于 JSON-RPC 2.0 + stdio 换行分隔 JSON，不依赖额外 MCP SDK；`stdout` 只输出协议消息，日志写 `stderr`。

## 3 个 MCP 工具

| 工具 | 参数 | 后端接口 | 返回 |
|---|---|---|---|
| `search_product` | `keyword`（必填）、`limit`（默认 5） | `GET /wx/goods/list` | `keyword`、`count`、`items[{goodsId, name, retailPrice}]` |
| `add_to_cart` | `goodsId`（必填）、`number`（默认 1）、`productId`（可选，缺省自动查 `/wx/goods/detail` 取首个规格） | `POST /wx/cart/add` | `goodsId`、`productId`、`number`、`cartGoodsCount` |
| `get_cart` | 无 | `GET /wx/cart/index` | `cartList[...]`、`goodsCount`、`goodsAmount` |

鉴权由 `litemall_client.get_token()` 自动完成（调用 `/wx/auth/login`，token 内存缓存、失败自动刷新）；账号与地址走环境变量，示例见 `mcp_config.example.json`。数据库断言使用独立的 `LITEMALL_DB_*` 变量，避免与 pytest 用例的 `TEST_DB_*` 在同一终端串扰。

## 接入 Trae / Cline

1. 复制 `mcp_config.example.json` 中的 `mcpServers.litemall` 配置，把 `command` / `args` 改为你本机的 Python 与 `server.py` 绝对路径。
2. 粘贴到客户端的 MCP 配置文件：
   - **Cline（VS Code）**：命令面板打开 `Cline: Open MCP Settings`（对应 `cline_mcp_settings.json`）
   - **Trae**：设置 → MCP → 添加自定义 MCP Server（配置入口随版本变化，以客户端界面为准）
3. 重启/刷新 MCP 连接，确认 `litemall` 下出现 `search_product`、`add_to_cart`、`get_cart` 三个工具。

## 给 Agent 的任务提示词

> 使用 litemall MCP 工具完成端到端验证：搜索关键词「毛巾」的商品，从结果中选第一个商品加购 2 件，再调用 get_cart 确认购物车中存在该商品且数量为 2；随后通过 MySQL 查询 `litemall_cart` 表确认 `deleted=0` 的有效记录存在且数量一致。执行规范和断言标准遵循 `SKILL.md`，结束后清理测试购物车记录。

## 本地端到端验证（不依赖 Trae/Cline）

```powershell
.\.venv\Scripts\python.exe litemall_mcp\verify_e2e.py 毛巾
```

该脚本以真实 stdio 协议拉起 `server.py`，依次调用三个工具并查询 MySQL 断言，最后清理购物车。实测结果：

```
initialize: {'name': 'litemall-mcp', 'version': '1.0.0'} 2024-11-05
tools: ['search_product', 'add_to_cart', 'get_cart']
E2E PASS: 搜索 -> 加购 -> 查购物车 -> DB 断言全部通过
```

## 安全与限制

- 账号密码与数据库凭据只从环境变量读取，示例配置中的 `user123` 为商城公开测试账号；生产环境请替换并避免提交真实凭据。
- 仅覆盖商城搜索/加购/查购物车三个接口；DB 确认由 Agent 按 `SKILL.md` 自行执行 SQL 断言（不额外暴露数据库 MCP 工具）。
- 测试后务必按 `SKILL.md` 清理购物车，避免脏数据累积。
