import asyncio
import threading
import uuid
import json
import time
import html

from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from pydantic import BaseModel, Field

from stagehand import Stagehand, local_browser
from langchain_stagehand import StagehandMiddleware
from deepagents import create_deep_agent

load_dotenv()


# =========================
# 数据模型
# =========================

class Data(BaseModel):
    play_video: float = Field(description="视频播放量")
    title: str = Field(description="视频标题")
    name: str = Field(description="博主名称")


class DataList(BaseModel):
    data: list[Data] = Field(description="视频列表")


# =========================
# 并发配置
# =========================

# 同时运行的 Agent 数量
MAX_CONCURRENT_AGENTS = 3

# 后台任务线程池
EXECUTOR = ThreadPoolExecutor(
    max_workers=MAX_CONCURRENT_AGENTS
)

# 每个请求独立保存状态
RESULT_STORE = {}

# 线程锁，避免多个线程同时修改字典
RESULT_LOCK = threading.Lock()


# =========================
# HTML 页面
# =========================

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>八字风水分析</title>

<style>
body {
    font-family: sans-serif;
    max-width: 720px;
    margin: 40px auto;
    padding: 20px;
}

textarea {
    width: 100%;
    padding: 10px;
    font-size: 15px;
    box-sizing: border-box;
}

button {
    padding: 10px 30px;
    font-size: 16px;
    cursor: pointer;
}

#result {
    margin-top: 30px;
    border-top: 1px solid #ddd;
    padding-top: 20px;
    white-space: pre-wrap;
    line-height: 1.8;
    overflow-wrap: anywhere;
}
</style>
</head>

<body>

<h2>输入信息，获取分析结果</h2>

<form id="queryForm">

<textarea
    id="query"
    rows="4"
    placeholder="请输入你的问题"
    required
></textarea>

<br><br>

<button type="submit">提交</button>

</form>

<div id="result"></div>

<script>

const form = document.getElementById("queryForm");
const resultDiv = document.getElementById("result");

let currentRequestId = null;
let pollingTimer = null;


// 提交请求
form.addEventListener("submit", async function(event) {

    event.preventDefault();

    const query = document.getElementById("query").value.trim();

    if (!query) {
        resultDiv.textContent = "请输入内容。";
        return;
    }

    // 停止之前请求的轮询
    if (pollingTimer) {
        clearTimeout(pollingTimer);
    }

    resultDiv.textContent = "正在分析，请稍候……";

    try {

        const response = await fetch("/run", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                query: query
            })
        });

        const data = await response.json();

        if (!response.ok) {
            resultDiv.textContent = data.error || "提交失败";
            return;
        }

        // 记录当前请求的唯一 ID
        currentRequestId = data.request_id;

        // 开始轮询当前请求
        pollResult(currentRequestId);

    } catch (error) {
        resultDiv.textContent = "请求失败：" + error.message;
    }

});


// 查询指定请求的结果
async function pollResult(requestId) {

    try {

        const response = await fetch(
            "/result?id=" + encodeURIComponent(requestId)
        );

        const data = await response.json();

        // 如果用户已经提交了新请求，
        // 不再更新旧请求的页面结果
        if (requestId !== currentRequestId) {
            return;
        }

        if (!response.ok) {
            resultDiv.textContent = data.error || "查询失败";
            return;
        }

        if (data.status === "pending") {

            resultDiv.textContent = "正在分析，请稍候……";

            pollingTimer = setTimeout(function() {
                pollResult(requestId);
            }, 1500);

        } else if (data.status === "completed") {

            resultDiv.textContent = data.result;

        } else if (data.status === "error") {

            resultDiv.textContent = "处理出错：" + data.error;

        }

    } catch (error) {

        if (requestId === currentRequestId) {

            resultDiv.textContent = "查询结果失败：" + error.message;

            pollingTimer = setTimeout(function() {
                pollResult(requestId);
            }, 3000);

        }

    }

}

</script>

</body>
</html>
"""


# =========================
# 请求状态管理
# =========================

def create_request(query: str) -> str:

    request_id = str(uuid.uuid4())

    with RESULT_LOCK:

        RESULT_STORE[request_id] = {
            "query": query,
            "status": "pending",
            "result": "",
            "error": None,
            "created_at": time.time()
        }

    return request_id


def update_request(request_id: str, **kwargs):

    with RESULT_LOCK:

        if request_id in RESULT_STORE:
            RESULT_STORE[request_id].update(kwargs)


def get_request(request_id: str):

    with RESULT_LOCK:

        data = RESULT_STORE.get(request_id)

        if data is None:
            return None

        # 返回副本，避免外部修改原始数据
        return data.copy()


# =========================
# Agent 处理层
# =========================

async def process_query(user_query: str) -> str:

    browser = await local_browser.launch(headless=True)

    try:

        stagehand = await Stagehand.create(
            browser=browser
        )

        model = ChatDeepSeek(
            model="deepseek-flash",
            temperature=0,
            max_retries=2,
            max_tokens=None,
            timeout=None,
        )

        agent = create_deep_agent(
            model=model,
            response_format=ToolStrategy(DataList),
            middleware=[
                StagehandMiddleware(
                    stagehand=stagehand
                )
            ]
        )

        res = await agent.ainvoke({
            "messages": [
                ("user", user_query)
            ]
        })

        # 结构化输出优先从 structured_response 读取
        structured_result = res.get("structured_response")

        if structured_result is not None:

            if isinstance(structured_result, BaseModel):
                return structured_result.model_dump_json(
                    indent=2
                )

            return json.dumps(
                structured_result,
                ensure_ascii=False,
                indent=2
            )

        # 兼容没有 structured_response 的情况
        messages = res.get("messages", [])

        if messages:

            content = messages[-1].content

            if isinstance(content, str):
                return content

            return json.dumps(
                content,
                ensure_ascii=False,
                indent=2
            )

        return "Agent 未返回结果。"

    finally:

        await browser.close()


# =========================
# 后台任务
# =========================

async def run_agent_task(request_id: str, query: str):

    try:

        result_text = await process_query(query)

        update_request(
            request_id,
            status="completed",
            result=result_text
        )

    except Exception as e:

        update_request(
            request_id,
            status="error",
            error=str(e)
        )


def run_agent_in_thread(request_id: str, query: str):

    """
    每个任务在线程中运行独立的 asyncio 事件循环。
    """

    try:

        asyncio.run(
            run_agent_task(request_id, query)
        )

    except Exception as e:

        update_request(
            request_id,
            status="error",
            error=str(e)
        )


# =========================
# HTTP 服务
# =========================

class Handler(BaseHTTPRequestHandler):

    def log_message(self, *args):
        pass

    def do_GET(self):

        parsed = urlparse(self.path)

        if parsed.path == "/":

            self.send_html(HTML_PAGE)
            return

        if parsed.path == "/result":

            params = parse_qs(parsed.query)

            request_id = params.get("id", [""])[0]

            data = get_request(request_id)

            if data is None:

                self.send_json(
                    {
                        "error": "请求不存在或已过期"
                    },
                    status=404
                )

                return

            self.send_json({
                "status": data["status"],
                "result": data["result"],
                "error": data["error"]
            })

            return

        self.send_json(
            {"error": "Not Found"},
            status=404
        )

    def do_POST(self):

        parsed = urlparse(self.path)

        if parsed.path != "/run":

            self.send_json(
                {"error": "Not Found"},
                status=404
            )

            return

        try:

            length = int(
                self.headers.get("Content-Length", "0")
            )

            body = self.rfile.read(length)

            payload = json.loads(
                body.decode("utf-8")
            )

            query = payload.get("query", "").strip()

        except Exception:

            self.send_json(
                {"error": "请求格式错误"},
                status=400
            )

            return

        if not query:

            self.send_json(
                {"error": "请输入内容"},
                status=400
            )

            return

        # 创建独立请求
        request_id = create_request(query)

        # 在线程池中提交任务
        EXECUTOR.submit(
            run_agent_in_thread,
            request_id,
            query
        )

        # 立即返回请求 ID，不等待 Agent 完成
        self.send_json({
            "request_id": request_id,
            "status": "pending"
        })

    # ---------------------

    def send_json(self, data, status=200):

        body = json.dumps(
            data,
            ensure_ascii=False
        ).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.send_header(
            "Content-Length",
            str(len(body))
        )

        self.send_header(
            "Cache-Control",
            "no-store"
        )

        self.end_headers()

        self.wfile.write(body)

    def send_html(self, html_content):

        body = html_content.encode("utf-8")

        self.send_response(200)

        self.send_header(
            "Content-Type",
            "text/html; charset=utf-8"
        )

        self.send_header(
            "Content-Length",
            str(len(body))
        )

        self.end_headers()

        self.wfile.write(body)


# =========================
# 启动服务器
# =========================

def start_web_server(port=8000):

    server = ThreadingHTTPServer(
        ("0.0.0.0", port),
        Handler
    )

    print(f"本机访问：http://127.0.0.1:{port}")

    print(f"局域网访问：http://<你的IPv4地址>:{port}")

    print(
        f"Agent 最大并发数：{MAX_CONCURRENT_AGENTS}"
    )

    try:

        server.serve_forever()

    except KeyboardInterrupt:
        print("正在关闭服务器……")

    finally:

        server.shutdown()
        server.server_close()

        EXECUTOR.shutdown(
            wait=False,
            cancel_futures=True
        )


if __name__ == "__main__":

    start_web_server()







# 公开的MCP服务一般不做身份校验，一单涉及个人数据或者内部系统，就需要先过鉴权。
# 平时遇到的主要是两种token和OAuth

# token方式：适用于服务端依靠Authorization:Bearer<token>请求头完成身份校验的场景
# 调用时传入MCP服务地址与token，FastMCP会自动把token封装成标准的Bearer头部，将鉴权
# 头带上。token一般由服务端在控制台合成

# from fastmcp.client import Client
# Client('http://mcpxxx', auth='token') 第一个参数是mcp地址，第二个参数是token
# async with MCPAdapter(Client('http://mcpxx', auth='token')) as mcp:
#   tools = await mcp.list_tools()


# oauth方式：auth也支持传入字面量'oauth', fastmcp会自动跑完整套授权链路：授权发现，
# 动态客户端注册，唤起浏览器登录，令牌交换。默认令牌只存在在内存里，程序退出就失效，下次
# 运行还得重新登录一次。不想反复登录，就用持久化写法

# from fastmcp.client.auth import OAuth
# oauth = OAuth(mcp_url="https://example.com/mcp",token_storage=...)
# client = Client("https://example.com/mcp",auth=oauth)