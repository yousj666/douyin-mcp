"""封装抖音官方 douyin-open-cli（已验证 1.0.10）。

约定（实测）：
- 全部命令输出 JSON 到 stdout；业务失败时 exit code 仍为 0，必须读 JSON 里
  的 ok 字段判断成功，不能看退出码。
- 未登录时业务命令返回 ok=false + error.code == "AUTH_REQUIRED"。
- stderr 里有升级提示与 `xrandr: not found` 这类警告，与业务结果无关。
- 扫码登录用 auth login --begin（返回 qr_image_path）+ auth login --complete
  轮询；一次扫码官方称有效期 1 天，access token 过期时 CLI 会自动尝试续期。
"""
import json
import os
import shutil
import subprocess

from . import errors

DEFAULT_TIMEOUT = 120


def find_official_cli():
    """定位官方 CLI：PATH、~/.local/bin，或 DOUYIN_OPEN_CLI 环境变量。"""
    env = os.environ.get("DOUYIN_OPEN_CLI")
    if env and os.path.isfile(env):
        return env
    p = shutil.which("douyin-open-cli")
    if p:
        return p
    cand = os.path.expanduser("~/.local/bin/douyin-open-cli")
    if os.path.isfile(cand):
        return cand
    return None


def cli_available():
    return find_official_cli() is not None


def run(args, timeout=DEFAULT_TIMEOUT):
    """跑一条官方 CLI 命令，返回解析后的 JSON dict；解析失败返回错误信封。"""
    exe = find_official_cli()
    if not exe:
        return errors.err(
            "official_cli_missing",
            "未找到官方 douyin-open-cli。请先安装："
            "curl 官方 install.sh 验证后安装，或执行 douyin-mcp install-official。"
            "安装指南：https://lf-aihub.douyinpic.com/obj/developer/"
            "douyin-open-cli/douyin-open-cli-installation-guide.md",
        )
    try:
        proc = subprocess.run(
            [exe] + list(args),
            capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return errors.err("official_cli_timeout", f"官方 CLI 超时（{timeout}s）：{' '.join(args)}")
    except OSError as e:
        return errors.err("official_cli_exec_failed", f"无法执行官方 CLI：{e}")
    out = (proc.stdout or "").strip()
    if not out:
        return errors.err("official_cli_empty_output",
                          f"官方 CLI 无输出：{' '.join(args)}",
                          {"stderr": (proc.stderr or "")[:500]})
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return errors.err("official_cli_bad_output",
                          f"官方 CLI 返回了非 JSON：{out[:300]}")
    if isinstance(data, dict) and data.get("ok") is False:
        err = data.get("error") or {}
        if err.get("code") == "AUTH_REQUIRED":
            return errors.not_logged_in()
        return errors.err(
            "official_cli_error",
            err.get("message", "官方 CLI 返回错误"),
            {"code": err.get("code"), "raw": data},
        )
    return data if isinstance(data, dict) else errors.ok(data)


def version():
    exe = find_official_cli()
    if not exe:
        return errors.err("official_cli_missing", "未找到官方 douyin-open-cli")
    try:
        proc = subprocess.run([exe, "--version"], capture_output=True,
                              text=True, timeout=30)
        return errors.ok({"version": (proc.stdout or "").strip() or None,
                          "path": exe})
    except OSError as e:
        return errors.err("official_cli_exec_failed", str(e))


# ---- 认证 ----

def auth_status():
    return run(["auth", "status"])


def auth_login_begin(force=False):
    args = ["auth", "login", "--begin"]
    if force:
        args.append("--force")
    return run(args, timeout=180)


def auth_login_complete():
    return run(["auth", "login", "--complete"], timeout=180)


def auth_logout():
    return run(["auth", "logout"])


def logged_in():
    """只读的状态判断：返回 (bool, status_dict)。"""
    st = auth_status()
    if not st.get("ok"):
        return False, st
    return bool(st.get("data", {}).get("logged_in")), st


# ---- 作品 ----

def video_list(count=10, max_time=0):
    args = ["video", "list", "--count", str(count)]
    if max_time:
        args += ["--max-time", str(max_time)]
    return run(args)


def video_get(video_id):
    return run(["video", "get", "--video-id", str(video_id)])


def video_text(video_id):
    return run(["video", "text", "--video-id", str(video_id)])


# ---- 评论（只读） ----

def comment_list(video_id, page_size=20, page_token="0"):
    return run(["comment", "list", "--video-id", str(video_id),
                "--page-size", str(page_size), "--page-token", str(page_token)])


def comment_reply_list(video_id, comment_id, page_size=20, page_token="0"):
    return run(["comment", "reply-list", "--video-id", str(video_id),
                "--comment-id", str(comment_id),
                "--page-size", str(page_size), "--page-token", str(page_token)])


# ---- 用户 ----

def user_profile():
    return run(["user", "profile"])


def user_likes(count=10):
    return run(["user", "likes", "--count", str(count)])


def user_favorites(count=10):
    return run(["user", "favorites", "--count", str(count)])


def user_following(count=10):
    return run(["user", "following", "--count", str(count)])


def user_mutuals(count=10, offset=0):
    return run(["user", "mutuals", "--count", str(count),
                "--offset", str(offset)])


def user_follower_count():
    return run(["user", "follower-count"])


# ---- 历史 ----

def history_video(count=10):
    return run(["history", "video", "--count", str(count)])


def history_live(count=10, cursor=0):
    return run(["history", "live", "--count", str(count),
                "--cursor", str(cursor)])


def history_comment(count=10, start_time=0, end_time=0):
    args = ["history", "comment", "--count", str(count)]
    if start_time:
        args += ["--start-time", str(start_time)]
    if end_time:
        args += ["--end-time", str(end_time)]
    return run(args)


# ---- AI 分身（官方 CLI 唯一可用的写路径：以分身身份回评） ----

def avatar_comment_create(video_id, comment_id, text, level=1, parent_id=0):
    args = ["avatar", "comment", "create",
            "--video-id", str(video_id),
            "--comment-id", str(comment_id),
            "--level", str(level),
            "--text", text, "--yes"]
    if parent_id:
        args += ["--parent-id", str(parent_id)]
    return run(args, timeout=180)


def avatar_biz_list():
    return run(["avatar", "biz", "list"])
