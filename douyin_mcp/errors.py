"""统一的 JSON 信封。所有 MCP 工具与 CLI 命令都返回这种结构，绝不编造数据。"""
import json


def ok(data, **extra):
    out = {"ok": True, "data": data}
    out.update(extra)
    return out


def err(code, message, details=None):
    out = {"ok": False, "error": {"code": code, "message": message}}
    if details is not None:
        out["error"]["details"] = details
    return out


def not_logged_in(hint="请先扫码登录：douyin-mcp login，或调 douyin_login_qr"):
    return err("not_logged_in", "未登录抖音账号。" + hint)


def dumps(payload):
    return json.dumps(payload, ensure_ascii=False, indent=2)


NOT_LOGGED_IN = not_logged_in()
