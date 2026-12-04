"""douyin-mcp 命令行：CLI + MCP 服务器共用同一套工具逻辑。

用法示例：
  douyin-mcp login              # 扫码登录（官方 CLI，显示二维码路径）
  douyin-mcp login --complete   # 扫码后核对登录结果
  douyin-mcp browser-login      # 浏览器会话扫码登录（写操作用）
  douyin-mcp status             # 登录状态
  douyin-mcp doctor             # 环境自检
  douyin-mcp hot -n 5           # 热榜
  douyin-mcp search 美食 -n 5   # 公开搜索
  douyin-mcp mcp                # 启动 MCP 服务器（stdio）
"""
import argparse
import json
import sys
import time

from . import __version__, browser as browser_mod
from . import errors, official, tools


def _print(payload):
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def _cmd_login(args):
    if args.complete:
        _print(tools.login_complete())
        return 0
    r = tools.login_qr(force=args.force)
    _print(r)
    if not r.get("ok"):
        return 1
    data = r.get("data") or {}
    if data.get("status") == "success":
        print("已有有效登录态，无需扫码。")
        return 0
    qr = data.get("qr_image_path")
    if qr:
        print(f"\n请用抖音 App「扫一扫」扫描二维码：{qr}")
        print(f"有效期至：{data.get('expires_at')}")
    try:
        input("\n扫码并在抖音里点确认后，按回车核对登录结果……")
    except (KeyboardInterrupt, EOFError):
        print("\n已取消。可稍后执行 douyin-mcp login --complete 核对。")
        return 0
    deadline = time.time() + 180
    while time.time() < deadline:
        c = tools.login_complete()
        _print(c)
        cdata = (c.get("data") or {}) if c.get("ok") else {}
        if c.get("ok") and cdata.get("status") in ("success", "completed"):
            print("登录成功。")
            return 0
        if c.get("ok") and cdata.get("status") == "pending":
            time.sleep(int(cdata.get("retry_after_seconds") or 5))
            continue
        return 1
    print("核对超时，请重新执行 douyin-mcp login --complete。")
    return 1


def _cmd_browser_login(args):
    b = browser_mod.Browser()
    r = b.qr_login(timeout=args.timeout, headed=args.headed)
    _print(r)
    if r.get("ok") and (r.get("data") or {}).get("status") == "success":
        print("浏览器会话登录成功。")
        return 0
    qr = (r.get("data") or {}).get("qr_image_path")
    if qr:
        print(f"二维码图片：{qr}（请用抖音 App 扫码；超时请重跑本命令刷新）")
    return 0 if r.get("ok") else 1


def main(argv=None):
    p = argparse.ArgumentParser(prog="douyin-mcp",
                                description="抖音 CLI + MCP 服务器（扫码登录）")
    p.add_argument("--version", action="version",
                   version=f"douyin-mcp {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    pl = sub.add_parser("login", help="扫码登录（官方 CLI）")
    pl.add_argument("--begin", action="store_true", help="只发码，不等待")
    pl.add_argument("--complete", action="store_true", help="只核对扫码结果")
    pl.add_argument("--force", action="store_true", help="强制重新授权")
    pl.set_defaults(fn=_cmd_login)

    pb = sub.add_parser("browser-login", help="浏览器会话扫码登录（写操作用）")
    pb.add_argument("--headed", action="store_true",
                    help="显示浏览器窗口（遇到滑块验证码时自己拖）")
    pb.add_argument("--timeout", type=int, default=180, help="等待扫码秒数")
    pb.set_defaults(fn=_cmd_browser_login)

    ps = sub.add_parser("status", help="登录状态")
    ps.set_defaults(fn=lambda a: (_print(tools.login_status()), 0)[1])

    po = sub.add_parser("logout", help="退出登录（官方授权 + 浏览器会话）")
    po.set_defaults(fn=lambda a: (_print(tools.logout()), 0)[1])

    pd = sub.add_parser("doctor", help="环境自检")
    pd.set_defaults(fn=lambda a: (_print(tools.doctor()), 0)[1])

    pv = sub.add_parser("video", help="作品查询")
    pv_sub = pv.add_subparsers(dest="op", required=True)
    vl = pv_sub.add_parser("list", help="自己发布的作品")
    vl.add_argument("-n", "--count", type=int, default=10)
    vl.set_defaults(fn=lambda a: (_print(tools.my_videos(a.count)), 0)[1])
    vg = pv_sub.add_parser("get", help="任意公开视频详情")
    vg.add_argument("video")
    vg.set_defaults(fn=lambda a: (_print(tools.video_info(a.video)), 0)[1])
    vt = pv_sub.add_parser("text", help="作品文本提取")
    vt.add_argument("video_id")
    vt.set_defaults(fn=lambda a: (_print(official.video_text(a.video_id)), 0)[1])

    pc = sub.add_parser("comment", help="评论")
    pc_sub = pc.add_subparsers(dest="op", required=True)
    cl = pc_sub.add_parser("list", help="查视频评论")
    cl.add_argument("video")
    cl.add_argument("-n", "--count", type=int, default=20)
    cl.set_defaults(fn=lambda a: (_print(tools.comments(a.video, a.count)), 0)[1])
    cp = pc_sub.add_parser("post", help="以本人身份发评论")
    cp.add_argument("video")
    cp.add_argument("text")
    cp.set_defaults(fn=lambda a: (_print(tools.comment(a.video, a.text)), 0)[1])
    cr = pc_sub.add_parser("reply", help="以本人身份回复评论")
    cr.add_argument("video")
    cr.add_argument("comment_id")
    cr.add_argument("text")
    cr.set_defaults(
        fn=lambda a: (_print(tools.reply_comment(a.video, a.comment_id, a.text)), 0)[1])

    pu = sub.add_parser("user", help="用户")
    pu_sub = pu.add_subparsers(dest="op", required=True)
    up = pu_sub.add_parser("profile", help="自己资料")
    up.set_defaults(fn=lambda a: (_print(official.user_profile()), 0)[1])
    ul = pu_sub.add_parser("likes", help="自己点赞过的作品")
    ul.add_argument("-n", "--count", type=int, default=10)
    ul.set_defaults(fn=lambda a: (_print(tools.my_likes(a.count)), 0)[1])
    uf = pu_sub.add_parser("favorites", help="自己收藏的作品")
    uf.add_argument("-n", "--count", type=int, default=10)
    uf.set_defaults(fn=lambda a: (_print(tools.my_favorites(a.count)), 0)[1])
    ug = pu_sub.add_parser("following", help="自己关注列表")
    ug.add_argument("-n", "--count", type=int, default=10)
    ug.set_defaults(fn=lambda a: (_print(official.user_following(a.count)), 0)[1])
    um = pu_sub.add_parser("info", help="任意公开用户信息")
    um.add_argument("user")
    um.set_defaults(fn=lambda a: (_print(tools.user_info(a.user)), 0)[1])

    ph = sub.add_parser("history", help="自己的观看/互动历史")
    ph.add_argument("kind", nargs="?", default="video",
                    choices=["video", "live", "comment"])
    ph.add_argument("-n", "--count", type=int, default=10)
    ph.set_defaults(fn=lambda a: (_print(tools.history(a.kind, a.count)), 0)[1])

    pt = sub.add_parser("hot", help="抖音热榜（无需登录）")
    pt.add_argument("-n", "--count", type=int, default=10)
    pt.add_argument("--tab", default="realtime")
    pt.set_defaults(fn=lambda a: (_print(tools.hot(a.count, a.tab)), 0)[1])

    ps2 = sub.add_parser("search", help="公开搜索（无需登录）")
    ps2.add_argument("keyword")
    ps2.add_argument("-n", "--count", type=int, default=10)
    ps2.set_defaults(fn=lambda a: (_print(tools.search(a.keyword, a.count)), 0)[1])

    pf = sub.add_parser("feed", help="推荐流（需要浏览器登录）")
    pf.add_argument("-n", "--count", type=int, default=10)
    pf.set_defaults(fn=lambda a: (_print(tools.feed(a.count)), 0)[1])

    pk = sub.add_parser("like", help="以本人身份点赞")
    pk.add_argument("video")
    pk.set_defaults(fn=lambda a: (_print(tools.like(a.video)), 0)[1])

    pv2 = sub.add_parser("favorite", help="以本人身份收藏")
    pv2.add_argument("video")
    pv2.set_defaults(fn=lambda a: (_print(tools.favorite(a.video)), 0)[1])

    pw = sub.add_parser("follow-author", help="以本人身份关注视频作者")
    pw.add_argument("video")
    pw.set_defaults(fn=lambda a: (_print(tools.follow_author(a.video)), 0)[1])

    pv3 = sub.add_parser("publish", help="发视频（开放平台，需先填 Key）")
    pv3.add_argument("video", help="本地视频文件路径")
    pv3.add_argument("--text", default="", help="视频文案")
    pv3.set_defaults(fn=lambda a: (_print(tools.publish_video(a.video, a.text)), 0)[1])

    pm = sub.add_parser("mcp", help="启动 MCP 服务器（stdio）")
    pm.set_defaults(fn=lambda a: (_run_mcp(), 0)[1])

    args = p.parse_args(argv)
    try:
        return args.fn(args)
    except KeyboardInterrupt:
        print("\n已取消。")
        return 130


def _run_mcp():
    from .server import main as server_main
    server_main()
    return 0


if __name__ == "__main__":
    sys.exit(main())
