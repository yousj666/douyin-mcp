#!/usr/bin/env python3
"""冒烟测试：无需登录。启动 MCP 服务器（stdio），列出工具，调几个只读工具，
核对未登录时返回 not_logged_in、热榜返回真实数据。"""
import json
import subprocess
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VENV_PY = os.path.join(ROOT, "venv", "bin", "python")
PY = VENV_PY if os.path.exists(VENV_PY) else sys.executable


def mcp_call(proc, method, params=None):
    req = {"jsonrpc": "2.0", "id": 1, "method": method,
           "params": params or {}}
    proc.stdin.write(json.dumps(req) + "\n")
    proc.stdin.flush()
    line = proc.stdout.readline()
    return json.loads(line) if line else {}


def main():
    proc = subprocess.Popen(
        [PY, "-m", "douyin_mcp.server"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        text=True, cwd=ROOT)
    try:
        print("== initialize ==")
        r = mcp_call(proc, "initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "smoke-test", "version": "0.1.0"}})
        print("server:", (r.get("result") or {}).get("serverInfo"))

        print("== tools/list ==")
        r = mcp_call(proc, "tools/list")
        names = [t["name"] for t in (r.get("result") or {}).get("tools", [])]
        print(f"tools ({len(names)}): {names}")
        assert len(names) >= 20, "工具数量不足"

        def call_tool(name, args=None):
            r = mcp_call(proc, "tools/call",
                         {"name": name, "arguments": args or {}})
            content = (r.get("result") or {}).get("content") or []
            text = "".join(c.get("text", "") for c in content)
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return {"_raw": text[:300]}

        print("== douyin_login_status (expect not logged in) ==")
        r = call_tool("douyin_login_status")
        print(json.dumps(r, ensure_ascii=False)[:400])
        assert r.get("ok") is True
        assert r.get("data", {}).get("official_logged_in") is False

        print("== douyin_hot (expect real data) ==")
        r = call_tool("douyin_hot", {"count": 3})
        print(json.dumps(r, ensure_ascii=False)[:400])
        assert r.get("ok") is True, f"hot failed: {r}"
        assert len(r.get("data") or []) >= 1, "热榜为空"

        print("== douyin_my_videos (expect not_logged_in) ==")
        r = call_tool("douyin_my_videos", {"count": 3})
        print(json.dumps(r, ensure_ascii=False)[:300])
        assert r.get("ok") is False
        assert r.get("error", {}).get("code") == "not_logged_in"

        print("\nSMOKE TEST PASSED")
        return 0
    finally:
        proc.kill()


if __name__ == "__main__":
    sys.exit(main())
