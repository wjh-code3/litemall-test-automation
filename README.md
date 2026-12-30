# 自动化测试项目说明

基于 `pytest + requests + PyYAML + Allure` 的接口与基础功能测试项目，包含：
- 根目录的 pytest 基础练习用例（Allure 演示、购物车计价、手机号校验、数据库查询等）
- `api_auto_framework/` 下的商城 API 自动化测试框架（公共接口 + 本地鉴权业务链路）

> **命令说明**：本文档所有命令均为 **Windows PowerShell** 写法，默认在项目根目录 `C:\Users\wjh30\PyCharmMiscProject\tests` 下执行，并直接调用虚拟环境内的 `.\.venv\Scripts\python.exe` / `.\.venv\Scripts\pytest.exe`，**不要求把 Python 加入 PATH**。若使用 CMD，激活与设置环境变量的语法差异见文末「CMD 差异」。
> 若 Windows PowerShell 5.1 下出现中文输出乱码，先执行一次：`[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; $env:PYTHONIOENCODING = "utf-8"`。

## 目录结构

```
tests/
├── pytest.ini                      # 根目录 pytest 配置（pythonpath / testpaths / marker）
├── .gitignore
├── test_allure_demo.py             # Allure 报告演示用例
├── test_cart.py / test_phone.py    # 基础功能单测
├── test_db.py                      # fixture 前后置演示（模拟连接）
├── test_db_select.py               # 真实 MySQL 查询用例（@local_service）
└── api_auto_framework/
    ├── pytest.ini                  # 框架独立运行配置
    ├── run.py                      # 统一执行入口
    ├── requirements.txt            # 锁定的 Python 依赖
    ├── config/setting.py           # 环境配置（环境变量驱动）
    ├── common/                     # base_request / config_loader / yaml_handler
    ├── data/                       # 数据驱动 YAML（搜索、登录、加购）
    ├── test_cases/
    │   ├── conftest.py             # 服务可用性、登录 token、购物车清理 fixture
    │   ├── test_search.py          # 淘宝搜索联想词（公网，不依赖本地服务）
    │   ├── test_login_api.py       # 商城登录正向/负向
    │   └── test_cart_api.py        # 购物车加购正向/负向、未鉴权拦截
    ├── litemall-master/            # 内嵌被测商城源码（未改动，git 已忽略）
    └── libs/                       # 商城服务 jar 包（git 已忽略）
```

## 环境安装

```powershell
py -3 -m venv .venv                                      # 或 python -m venv .venv
.\.venv\Scripts\pip.exe install -r api_auto_framework\requirements.txt
```

可选：激活虚拟环境后可直接敲 `python` / `pytest`（若提示禁止运行脚本，先执行 `Set-ExecutionPolicy -Scope Process Bypass`）：

```powershell
.\.venv\Scripts\Activate.ps1
```

生成可视化报告还需单独安装 [Allure 命令行工具](https://allurereport.org/docs/install/) 并加入 `PATH`。

## 运行方式

在根目录或 `api_auto_framework/` 目录均可直接执行：

```powershell
.\.venv\Scripts\pytest.exe -q                       # 全量执行
.\.venv\Scripts\pytest.exe -m "not local_service"   # 只跑不依赖本地服务的用例
.\.venv\Scripts\pytest.exe -m local_service         # 只跑依赖本地商城/MySQL 的用例
```

框架入口：

```powershell
Set-Location api_auto_framework
..\.venv\Scripts\python.exe run.py                   # 执行测试并生成 report_data/（不阻塞）
..\.venv\Scripts\python.exe run.py --serve           # 执行后自动拉起 Allure 网页报告
..\.venv\Scripts\python.exe run.py --clean           # 运行前清空历史 Allure 结果
..\.venv\Scripts\python.exe -m common.yaml_handler   # 单独调试 common 下的模块（需用 -m 保证包路径）
```

## 环境变量

敏感信息与地址均不写死在源码中：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `TEST_ENV` | `test` | 激活 `test` 或 `dev` 环境 |
| `TEST_BASE_URL` | `http://localhost:8081` | 被测商城地址 |
| `TEST_DB_HOST` / `TEST_DB_PORT` | `127.0.0.1` / `3306` | MySQL 地址与端口 |
| `TEST_DB_USER` / `TEST_DB_PASS` | `root` / 空 | MySQL 账号密码（不配置则跳过真实 DB 用例） |
| `TEST_DB_NAME` | `litemall` | 数据库名 |
| `DEV_*` | 见 `config/setting.py` | dev 环境对应配置 |

PowerShell 示例（只影响当前终端会话）：

```powershell
$env:TEST_DB_NAME = "test"
$env:TEST_DB_USER = "test_user"
$env:TEST_DB_PASS = "test_pass_123"
.\.venv\Scripts\pytest.exe -q
```

如需清除某个变量：`Remove-Item Env:\TEST_DB_PASS`。

## 关于跳过（skip）与数据清理

- 标记 `@pytest.mark.local_service` 的用例依赖本地商城（8081）或 MySQL（3306）；服务未启动时自动 `skip`，不会导致整个测试套件失败，也不影响公网用例执行。
- 登录 token 由 session 级 fixture `login_token` 按需获取，通过 `auth_headers` 传递，不使用全局变量。
- 购物车用例通过 `clean_cart` fixture 在用例结束后调用 `/wx/cart/delete` 删除测试商品，避免脏数据累积。

## 本地服务启动（Windows，已实测跑通）

商城服务 `libs/litemall-wx-api-0.1.0-exec.jar` 强依赖 MySQL（内置 `mysql-connector-j` 与 MySQL 方言），需用 MySQL 而非 SQL Server。

**最省事的方式**——在项目根目录执行一键启动脚本，它会在各自独立的 PowerShell 窗口拉起 MySQL 与商城服务并等待端口就绪（关闭对应窗口即停止服务）：

```powershell
.\start_services.ps1
```

若想逐个手动启动，按下面步骤：

1. MySQL 8.4.9 免安装版位于 `D:\MySQL\mysql-8.4.9-winx64`，数据目录位于 `D:\MySQL\instance\data`（程序和数据都在 D 盘，不占 C 盘空间）。启动（单独开一个 PowerShell 窗口，保持窗口不关）：
   ```powershell
   & "D:\MySQL\mysql-8.4.9-winx64\bin\mysqld.exe" --basedir="D:\MySQL\mysql-8.4.9-winx64" --datadir="D:\MySQL\instance\data" --port=3306 --bind-address=127.0.0.1 --character-set-server=utf8mb4
   ```
   首次初始化（仅数据目录为空时执行）：在以上参数前加 `--initialize-insecure`，并去掉 `--bind-address`。
2. 商城库已按以下顺序导入（`litemall_schema.sql` 只建库和账号，表结构在 `litemall_table.sql`，默认账号见该 SQL 文件）：
   ```powershell
   $MYSQL = "D:\MySQL\mysql-8.4.9-winx64\bin\mysql.exe"
   & $MYSQL -h 127.0.0.1 -P 3306 -u root -e "source api_auto_framework/litemall-master/litemall-db/sql/litemall_schema.sql"
   & $MYSQL -h 127.0.0.1 -P 3306 -u root litemall -e "source api_auto_framework/litemall-master/litemall-db/sql/litemall_table.sql"
   & $MYSQL -h 127.0.0.1 -P 3306 -u root litemall -e "source api_auto_framework/litemall-master/litemall-db/sql/litemall_data.sql"
   ```
   > PowerShell 不支持 Linux 的 `<` 输入重定向，这里用 MySQL 客户端的 `source` 命令导入，效果等价且不会有中文编码问题；三条命令须在项目根目录执行。
3. 真实 DB 用例所需的 `test.users(name, is_active)` 与只读账号 `test_user/test_pass_123` 已创建。
4. 在 8081 启动商城服务（再单独开一个 PowerShell 窗口）：
   ```powershell
   java -jar api_auto_framework\libs\litemall-wx-api-0.1.0-exec.jar --server.port=8081
   ```
5. 带数据库凭据运行全量测试（25 条全部通过）：
   ```powershell
   $env:TEST_DB_NAME = "test"
   $env:TEST_DB_USER = "test_user"
   $env:TEST_DB_PASS = "test_pass_123"
   .\.venv\Scripts\pytest.exe -q
   ```

## 扩展项目：CI / UI 自动化 / 测试看板

### CI（GitHub Actions）

`.github/workflows/test.yml` 分两个 job：

- `public-and-unit`：push / PR 自动触发，在公共 runner 上执行 `pytest -m "not local_service"`（17 条），上传 Allure 原始结果；
- `full-regression`：手动触发（`workflow_dispatch`）时在 `self-hosted` runner 上执行全量 25 条，需在 runner 上预置 8081 商城与 3306 MySQL，并在仓库配置 `TEST_DB_USER` / `TEST_DB_PASS` secrets（可选 `TEST_DB_NAME`、`TEST_BASE_URL` variables）。

本地验证 CI 命令：

```powershell
.\.venv\Scripts\pytest.exe -m "not local_service" --alluredir=allure-results-public -p no:cacheprovider
```

### UI 自动化（`ui_auto/`）

Playwright + POM 分层框架：`pages/`（BasePage / LoginPage / CartPage）、`test_cases/`（5 条登录与加购 UI 用例）、`server.py`（静态商城前台 + `/api` 同源代理转发到真实 8081 后端）、`web/index.html`（统一 `data-testid` 定位）。

```powershell
Set-Location ui_auto
..\.venv\Scripts\pip.exe install -r requirements.txt
..\.venv\Scripts\python.exe -m playwright install chromium
..\.venv\Scripts\pytest.exe -q        # 5 passed，自动拉起 8099 前台服务并清理购物车
```

说明：商城 jar 仅提供后端 API、无 Web 页面，因此前台为随项目提供的轻量测试页，页面请求经代理打到真实商城接口，不是纯 mock。

### 测试看板（`test_platform/`）

FastAPI + SQLite 轻量平台：解析 Allure `*-result.json` 入库，提供用例库、按项目统计、通过率与失败详情看板（`/api/summary`、`/api/runs`、`/api/cases`）。

```powershell
# 在项目根目录（需要 25 条全量时，先按上文设置 TEST_DB_* 环境变量）
.\.venv\Scripts\pytest.exe -q --alluredir=allure-results-latest
Set-Location test_platform
..\.venv\Scripts\python.exe cli.py ..\allure-results-latest --project api_auto_framework
..\.venv\Scripts\python.exe main.py   # 访问 http://127.0.0.1:8100
```

### MCP Server（`litemall_mcp/`）

将商城接口封装为 3 个 MCP 工具：`search_product`、`add_to_cart`、`get_cart`（Python + stdio，JSON-RPC 2.0，无额外 SDK 依赖），配套 `SKILL.md` 执行规范与断言标准、`mcp_config.example.json` 客户端配置示例。

```powershell
.\.venv\Scripts\pip.exe install -r litemall_mcp\requirements.txt
.\.venv\Scripts\python.exe litemall_mcp\verify_e2e.py 毛巾   # stdio 调 3 个工具 + MySQL 断言 + 购物车清理
```

接入 Trae / Cline：把 `mcp_config.example.json` 中的 `litemall` 项粘到客户端 MCP 配置，并将 `command`/`args` 换成实际 Python 与 `server.py` 路径，详见 `litemall_mcp/README.md`。

## CMD 差异（如使用命令提示符）

| 操作 | PowerShell | CMD |
|---|---|---|
| 激活虚拟环境 | `.\.venv\Scripts\Activate.ps1` | `.\.venv\Scripts\activate.bat` |
| 设置环境变量 | `$env:TEST_DB_PASS = "test_pass_123"` | `set TEST_DB_PASS=test_pass_123` |
| 清除环境变量 | `Remove-Item Env:\TEST_DB_PASS` | `set TEST_DB_PASS=` |
| 导入 SQL | `& $MYSQL ... -e "source <相对路径>"` | `"D:\...\mysql.exe" ... < api_auto_framework\...\litemall_schema.sql` |

## 已知限制

- 本机 SQL Server 2022 Express 可独立使用，但商城 jar 因 MySQL 驱动/方言不兼容，无法连接 SQL Server；DB 查询用例可按需另行适配。
- `litemall-master/` 与 `libs/` 体积较大（约 298MB），当前仅通过 `.gitignore` 排除版本管理，未从工作区移出；如需精简仓库可自行移到独立目录。
