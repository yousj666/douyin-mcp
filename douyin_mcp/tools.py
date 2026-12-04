"""工具逻辑层：CLI 与 MCP 服务器共用。每个函数返回统一 JSON 信封。"""
import os
import shutil
import sqlite3
import time

from . import browser as browser_mod
from . import errors, official, public, publish as publish_mod

CONFIG_DIR = os.path.expanduser("~/.config/douyin-mcp")
PROFILE_DIR = os.path.join(CONFIG_DIR, "profile")


def _browser_logged_in_by_cookies():
    """不启动浏览器，直接读 profile 的 Cookies 库查 sessionid（轻量状态检查）。
    返回 True/False，查不到时返回 None。"""
    db = os.path.join(PROFILE_DIR, "Network", "Cookies")
    if not os.path.isfile(db):
        return False
    try:
        # Chrome 时间：自 1601-01-01 起的微秒
        now_chrome = int((time.time() + 11644473600) * 1_000_000)
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        cur = con.execute(
            "SELECT COUNT(*) FROM cookies WHERE host_key LIKE '%douyin.com'"
            " AND name='sessionid' AND expires_utc > ?", (now_chrome,))
        n = cur.fetchone()[0]
        con.close()
        return n > 0
    except Exception:
        return None


# ---- 登录与状态 ----

def login_status():
    st = official.auth_status()
    if not st.get("ok"):
        return st
    data = dict(st.get("data") or {})
    out = {
        "official_logged_in": bool(data.get("logged_in")),
        "credential_status": data.get("credential_status"),
        "open_id": data.get("open_id"),
        "expires_at": data.get("expires_at"),
        "token_expired": data.get("token_expired"),
        "missing_scopes": data.get("missing_scopes"),
        "browser_logged_in": _browser_logged_in_by_cookies(),
    }
    return errors.ok(out)


def login_qr(force=False):
    """开始扫码登录（官方 CLI）：返回二维码图片路径与有效期。"""
    r = official.auth_login_begin(force=force)
    if not r.get("ok"):
        return r
    data = r.get("data") or {}
    if data.get("status") == "success":
        return errors.ok({"status": "success", "logged_in": True,
                          "qr_image_path": None,
                          "note": "已有有效登录态，无需扫码"})
    return errors.ok({
        "status": data.get("status", "pending"),
        "qr_image_path": data.get("qr_image_path"),
        "expires_at": data.get("expires_at"),
        "retry_after_seconds": data.get("retry_after_seconds"),
        "note": "请用抖音 App「扫一扫」扫描二维码图片完成授权，"
                "然后调用 douyin_login_complete 核对结果",
    })


def login_complete():
    return official.auth_login_complete()


def logout():
    r = official.auth_logout()
    browser_mod.Browser().clear_session()
    if not r.get("ok"):
        return r
    return errors.ok({"official_logged_out": True,
                      "browser_session_cleared": True})


def doctor():
    ver = official.version()
    return errors.ok({
        "official_cli": {
            "present": official.cli_available(),
            "version": (ver.get("data") or {}).get("version") if ver.get("ok") else None,
            "path": (ver.get("data") or {}).get("path") if ver.get("ok") else None,
        },
        "public_cli": {
            "present": public.public_available(),
            "path": public.find_public_cli(),
            "note": "可选依赖，提供公开搜索/热榜/公开视频信息",
        },
        "browser": {
            "chrome": browser_mod.find_chrome(),
            "chrome_present": browser_mod.chrome_available(),
            "profile_dir": PROFILE_DIR,
            "profile_exists": os.path.isdir(PROFILE_DIR),
            "browser_logged_in": _browser_logged_in_by_cookies(),
        },
        "config_dir": CONFIG_DIR,
    })


# ---- 公开读取 ----

def search(keyword, count=10):
    if not keyword or not keyword.strip():
        return errors.err("bad_argument", "keyword 不能为空")
    return public.search(keyword.strip(), count)


def hot(count=10, tab="realtime"):
    return public.hot(tab=tab, count=count)


def video_info(ref):
    vid = browser_mod.parse_video_id(ref)
    if not vid:
        return errors.err("bad_video_ref",
                          f"无法从 {ref!r} 解析视频 ID，请给视频链接或数字 ID")
    r = public.video(vid)
    if r.get("ok"):
        return r
    # 公开接口被墙时，退回官方接口（自己的作品，需登录）
    fb = official.video_get(vid)
    if fb.get("ok"):
        return errors.ok(fb.get("data"), source="official")
    return errors.err("video_info_failed",
                      "公开接口与官方接口都未拿到视频信息",
                      {"public_error": r.get("error"),
                       "official_error": (fb.get("error") or {})})


def user_info(ref):
    if not ref or ref.strip() in ("me", "self", "我", "自己"):
        return official.user_profile()
    sec_uid = browser_mod.parse_sec_uid(ref)
    return public.user(sec_uid)


def comments(ref, count=20):
    vid = browser_mod.parse_video_id(ref)
    if not vid:
        return errors.err("bad_video_ref",
                          f"无法从 {ref!r} 解析视频 ID，请给视频链接或数字 ID")
    r = public.comments(vid, count)
    if r.get("ok"):
        return r
    fb = official.comment_list(vid, page_size=min(count, 50))
    if fb.get("ok"):
        return errors.ok(fb.get("data"), source="official")
    return errors.err("comments_failed", "公开接口与官方接口都未拿到评论",
                      {"public_error": r.get("error"),
                       "official_error": (fb.get("error") or {})})


# ---- 推荐流与写操作（浏览器补充，未登录返回 not_logged_in） ----

def feed(count=10):
    return browser_mod.with_browser(lambda b: b.feed(count))


def comment(ref, text):
    vid = browser_mod.parse_video_id(ref)
    if not vid:
        return errors.err("bad_video_ref", f"无法解析视频 ID：{ref!r}")
    if not text or not text.strip():
        return errors.err("bad_argument", "评论内容不能为空")
    return browser_mod.with_browser(lambda b: b.comment_publish(vid, text.strip()))


def reply_comment(ref, comment_id, text):
    vid = browser_mod.parse_video_id(ref)
    if not vid:
        return errors.err("bad_video_ref", f"无法解析视频 ID：{ref!r}")
    if not text or not text.strip():
        return errors.err("bad_argument", "回复内容不能为空")
    return browser_mod.with_browser(
        lambda b: b.comment_publish(vid, text.strip(), reply_id=comment_id))


def like(ref):
    vid = browser_mod.parse_video_id(ref)
    if not vid:
        return errors.err("bad_video_ref", f"无法解析视频 ID：{ref!r}")
    return browser_mod.with_browser(lambda b: b.digg(vid))


def favorite(ref):
    vid = browser_mod.parse_video_id(ref)
    if not vid:
        return errors.err("bad_video_ref", f"无法解析视频 ID：{ref!r}")
    return browser_mod.with_browser(lambda b: b.collect(vid))


def follow_author(ref):
    vid = browser_mod.parse_video_id(ref)
    if not vid:
        return errors.err("bad_video_ref", f"无法解析视频 ID：{ref!r}")
    info = public.video(vid)
    author = None
    if info.get("ok"):
        data = info.get("data") or {}
        if isinstance(data, dict):
            a = data.get("author") or {}
            author = a.get("uid") or a.get("user_id") or a.get("sec_uid")
    if not author:
        return errors.err(
            "author_unresolved",
            "无法解析该视频的作者（公开接口被墙或无作者信息），"
            "请先确认视频链接正确，或在家庭宽带下重试")
    return browser_mod.with_browser(lambda b: b.follow(str(author)))


# ---- 自己账号（官方 CLI） ----

def my_videos(count=10):
    return official.video_list(count=count)


def my_likes(count=10):
    return official.user_likes(count=count)


def my_favorites(count=10):
    return official.user_favorites(count=count)


def history(kind="video", count=10):
    if kind == "video":
        return official.history_video(count=count)
    if kind == "live":
        return official.history_live(count=count)
    if kind == "comment":
        now_ms = int(time.time() * 1000)
        return official.history_comment(count=count,
                                        start_time=now_ms - 30 * 86400 * 1000,
                                        end_time=now_ms)
    return errors.err("bad_argument", "kind 只能是 video/live/comment")


def avatar_comment(ref, comment_id, text):
    vid = browser_mod.parse_video_id(ref)
    if not vid:
        return errors.err("bad_video_ref", f"无法解析视频 ID：{ref!r}")
    if not text or not text.strip():
        return errors.err("bad_argument", "回复内容不能为空")
    return official.avatar_comment_create(vid, comment_id, text.strip())


# ---- 发视频（开放平台 video.create，需自填 Key） ----

def publish_video(path, text=""):
    """发视频：上传 + 发布。无 Key 时返回 publish_key_missing，不会假装成功。"""
    return publish_mod.publish_video(path, text=text or "")
