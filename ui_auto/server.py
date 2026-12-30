"""轻量商城前台服务：静态页面 + 同源 API 代理（转发到真实 litemall 8081）。"""
import os
import requests
import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.staticfiles import StaticFiles

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.getenv("TEST_BASE_URL", "http://127.0.0.1:8081").rstrip("/")

app = FastAPI(title="litemall UI test sandbox")


@app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy(path: str, request: Request):
    headers = {k: v for k, v in request.headers.items()
               if k.lower() in ("content-type", "x-litemall-token")}
    body = await request.body()
    resp = requests.request(
        method=request.method,
        url=f"{BACKEND}/{path}",
        params=dict(request.query_params),
        data=body or None,
        headers=headers,
        timeout=10,
    )
    return Response(content=resp.content, status_code=resp.status_code,
                    media_type=resp.headers.get("content-type", "application/json"))


app.mount("/", StaticFiles(directory=os.path.join(BASE_DIR, "web"), html=True), name="web")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("UI_PORT", "8099")))
