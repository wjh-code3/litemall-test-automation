"""SQLite 数据层：用例库与执行记录持久化。"""
import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv("PLATFORM_DB", os.path.join(BASE_DIR, "data", "platform.db"))


def connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS test_cases (
                case_id TEXT PRIMARY KEY,
                project TEXT NOT NULL,
                title TEXT NOT NULL,
                module TEXT,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS test_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project TEXT NOT NULL,
                case_id TEXT NOT NULL,
                title TEXT NOT NULL,
                module TEXT,
                status TEXT NOT NULL,
                duration_ms INTEGER DEFAULT 0,
                error_message TEXT,
                batch TEXT NOT NULL,
                run_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_runs_batch ON test_runs(batch);
            CREATE INDEX IF NOT EXISTS idx_runs_status ON test_runs(status);
        """)


def _meta_value(item, name):
    for label in item.get("labels") or []:
        if label.get("name") == name:
            return label.get("value", "")
    return ""


def parse_allure_result(item):
    """把单条 Allure result.json 归一化为平台执行记录"""
    full_name = item.get("fullName") or item.get("name") or "unknown"
    details = item.get("statusDetails") or {}
    status = item.get("status", "unknown")
    if status == "broken":
        status = "failed"
    return {
        "case_id": full_name,
        "title": item.get("name") or full_name,
        "module": _meta_value(item, "feature") or _meta_value(item, "suite") or "默认模块",
        "status": status,
        "duration_ms": max(0, int(item.get("stop", 0)) - int(item.get("start", 0))),
        "error_message": details.get("message") or "",
    }


def insert_results(results, project: str, batch: str):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = []
    for item in results:
        row = parse_allure_result(item)
        rows.append((
            project, row["case_id"], row["title"], row["module"],
            row["status"], row["duration_ms"], row["error_message"], batch, now
        ))
    with connect() as conn:
        conn.executemany("""
            INSERT INTO test_runs
            (project, case_id, title, module, status, duration_ms, error_message, batch, run_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, rows)
        conn.executemany("""
            INSERT INTO test_cases (case_id, project, title, module, updated_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(case_id) DO UPDATE SET
                title=excluded.title, module=excluded.module, updated_at=excluded.updated_at
        """, [(r[1], r[0], r[2], r[3], now) for r in rows])
    return len(rows)


def get_summary():
    with connect() as conn:
        total_cases = conn.execute("SELECT COUNT(*) FROM test_cases").fetchone()[0]
        rows = conn.execute("""
            SELECT project,
                   COUNT(*) AS total,
                   SUM(CASE WHEN status='passed' THEN 1 ELSE 0 END) AS passed,
                   SUM(CASE WHEN status='failed' THEN 1 ELSE 0 END) AS failed,
                   SUM(CASE WHEN status='skipped' THEN 1 ELSE 0 END) AS skipped,
                   ROUND(AVG(duration_ms)) AS avg_ms
            FROM test_runs GROUP BY project ORDER BY project
        """).fetchall()
    return {"total_cases": total_cases, "by_project": [dict(r) for r in rows]}


def get_runs(project="", status="", limit=50):
    sql = "SELECT * FROM test_runs WHERE 1=1"
    params = []
    if project:
        sql += " AND project=?"
        params.append(project)
    if status:
        sql += " AND status=?"
        params.append(status)
    sql += " ORDER BY id DESC LIMIT ?"
    params.append(limit)
    with connect() as conn:
        return [dict(r) for r in conn.execute(sql, params).fetchall()]


def get_cases(limit=100):
    with connect() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM test_cases ORDER BY project, case_id LIMIT ?", (limit,)
        ).fetchall()]
