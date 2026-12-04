"""公开只读数据：热榜、搜索、任意公开视频/用户/评论。

通过 tamnd/douyin-cli（Apache-2.0，独立第三方，非字节官方）调用，
它用重写的 a_bogus 签名调 www.douyin.com/aweme/v1/web/* 接口，无需登录。

实测（沙箱，机房出口 IP）：
- hot 可用，返回真实热榜；
- search 返回空、video 报 Http 403——作者 README 已说明：除 hot 外，
  其余接口在机房/非中国 IP 下会被反机器人墙挡住（空响应或 __ac 挑战），
  在中国家庭宽带或暖过的浏览器会话下可用。
本模块绝不编造数据：拿不到就返回带原因的错误信封。
"""
import json
import re
import shutil
import subprocess

from . import errors

INSTALL_HINT = (
    "公开读取需要 tamnd/douyin-cli（可选依赖）："
    "go install github.com/tamnd/douyin-cli/cmd/douyin@latest，"
    "或 brew install tamnd/tap/douyin，或去 "
    "https://github.com/tamnd/douyin-cli/releases 下预编译包。"
)


def find_public_cli():
    return shutil.which("douyin")


def public_available():
    return find_public_cli() is not None


def _run(args, timeout=90):
    exe = find_public_cli()
    if not exe:
        return errors.err("public_cli_missing", "未安装公开读取工具。" + INSTALL_HINT)
    try:
        proc = subprocess.run(
            [exe] + list(args) + ["-o", "json"],
            capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return errors.err("public_cli_timeout", f"公开读取超时（{timeout}s）：{' '.join(args)}")
    except OSError as e:
        return errors.err("public_cli_exec_failed", f"无法执行公开读取工具：{e}")
    out = (proc.stdout or "").strip()
    if not out:
        return errors.err("public_read_empty", "公开读取无输出",
                          {"stderr": (proc.stderr or "")[:300]})
    if proc.returncode != 0:
        # tamnd 失败时 stdout 只有 []，ERROR 文本在 stderr，退出码非 0。
        # 退出码 0 且 stdout 是合法 JSON 时才算成功；否则如实报错。
        err_text = ((proc.stderr or "") + "\n" + out).strip()
        m = re.search(r"ERROR\s+(.+)", err_text, re.S)
        msg = (m.group(1).strip().splitlines()[0][:300] if m
               else err_text[:300])
        if ("403" in msg or "No results" in msg
                or "challenge" in msg.lower()):
            return errors.err(
                "anti_bot_blocked",
                "抖音反机器人墙挡住了本次请求（机房/非中国 IP 常见）。"
                "请在家庭宽带下重试，或先用浏览器登录后再用浏览器补充模块。",
                {"raw": msg})
        return errors.err("public_read_failed", msg or "公开读取失败")
    try:
        data = json.loads(out)
        return errors.ok(data)
    except json.JSONDecodeError:
        return errors.err("public_read_failed", out[:300])


def hot(tab="realtime", count=10):
    return _run(["hot", "--tab", tab, "-n", str(count)])


def search(keyword, count=10):
    return _run(["search", keyword, "-n", str(count)])


def video(video_id):
    return _run(["video", str(video_id)])


def user(sec_uid):
    return _run(["user", str(sec_uid)])


def posts(sec_uid, count=10):
    return _run(["posts", str(sec_uid), "-n", str(count)])


def comments(video_id, count=10):
    return _run(["comments", str(video_id), "-n", str(count)])
