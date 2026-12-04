"""MCP 服务器（stdio）：任何支持 MCP 的 AI 都能直接调抖音工具。

启动：douyin-mcp mcp
协议：MCP over stdio；全部工具返回 JSON 字符串，绝不编造数据。
登录态说明：官方 CLI 授权（扫码一次，官方称有效期 1 天）与浏览器会话
（写操作用）是两套独立登录态，douyin_login_status 会同时报告。
"""
import json

from mcp.server.fastmcp import FastMCP

from . import errors, tools

mcp = FastMCP("douyin-mcp")


def _dump(payload):
    return json.dumps(payload, ensure_ascii=False)


@mcp.tool()
def douyin_login_status() -> str:
    """查看登录状态：官方 CLI 授权 + 浏览器会话是否已登录。"""
    return _dump(tools.login_status())


@mcp.tool()
def douyin_login_qr(force: bool = False) -> str:
    """开始扫码登录：返回二维码图片路径（qr_image_path）与有效期。
    请把该 PNG 展示给用户扫码，扫完再调 douyin_login_complete 核对。"""
    return _dump(tools.login_qr(force=force))


@mcp.tool()
def douyin_login_complete() -> str:
    """核对扫码登录结果：用户扫码确认后调用，返回是否已登录。"""
    return _dump(tools.login_complete())


@mcp.tool()
def douyin_logout() -> str:
    """退出登录：清除官方 CLI 授权与浏览器会话。"""
    return _dump(tools.logout())


@mcp.tool()
def douyin_doctor() -> str:
    """环境自检：官方 CLI、公开读取工具、浏览器是否就绪，以及登录状态。"""
    return _dump(tools.doctor())


@mcp.tool()
def douyin_search(keyword: str, count: int = 10) -> str:
    """公开搜索视频与用户（无需登录；机房 IP 可能被抖音反机器人墙挡住）。"""
    return _dump(tools.search(keyword, count))


@mcp.tool()
def douyin_hot(count: int = 10, tab: str = "realtime") -> str:
    """抖音热榜（无需登录）。tab：realtime/video/music/star。"""
    return _dump(tools.hot(count, tab))


@mcp.tool()
def douyin_video_info(video: str) -> str:
    """查任意公开视频信息：标题、作者、点赞/评论/分享数。给视频链接或数字 ID。"""
    return _dump(tools.video_info(video))


@mcp.tool()
def douyin_user_info(user: str = "me") -> str:
    """查用户信息：给 sec_uid 或用户主页链接；不给或给 me 查自己（需登录）。"""
    return _dump(tools.user_info(user))


@mcp.tool()
def douyin_comments(video: str, count: int = 20) -> str:
    """查视频下的评论列表（作者、正文、点赞数）。给视频链接或数字 ID。"""
    return _dump(tools.comments(video, count))


@mcp.tool()
def douyin_feed(count: int = 10) -> str:
    """推荐流（需要浏览器登录）。"""
    return _dump(tools.feed(count))


@mcp.tool()
def douyin_comment(video: str, text: str) -> str:
    """以本人身份给视频发评论（需要浏览器登录；返回抖音服务器原始回包）。"""
    return _dump(tools.comment(video, text))


@mcp.tool()
def douyin_reply_comment(video: str, comment_id: str, text: str) -> str:
    """以本人身份回复一条评论（需要浏览器登录；返回抖音服务器原始回包）。"""
    return _dump(tools.reply_comment(video, comment_id, text))


@mcp.tool()
def douyin_like(video: str) -> str:
    """以本人身份给视频点赞（需要浏览器登录；返回抖音服务器原始回包）。"""
    return _dump(tools.like(video))


@mcp.tool()
def douyin_favorite(video: str) -> str:
    """以本人身份收藏视频（需要浏览器登录；返回抖音服务器原始回包）。"""
    return _dump(tools.favorite(video))


@mcp.tool()
def douyin_follow_author(video: str) -> str:
    """以本人身份关注该视频的作者（需要浏览器登录；返回抖音服务器原始回包）。"""
    return _dump(tools.follow_author(video))


@mcp.tool()
def douyin_my_videos(count: int = 10) -> str:
    """查自己发布的作品列表（需要官方 CLI 扫码登录）。"""
    return _dump(tools.my_videos(count))


@mcp.tool()
def douyin_my_likes(count: int = 10) -> str:
    """查自己点赞过的作品（需要官方 CLI 扫码登录）。"""
    return _dump(tools.my_likes(count))


@mcp.tool()
def douyin_my_favorites(count: int = 10) -> str:
    """查自己收藏的作品（需要官方 CLI 扫码登录）。"""
    return _dump(tools.my_favorites(count))


@mcp.tool()
def douyin_history(kind: str = "video", count: int = 10) -> str:
    """查自己的观看/互动历史（需要官方 CLI 扫码登录）。kind：video/live/comment。"""
    return _dump(tools.history(kind, count))


@mcp.tool()
def douyin_avatar_comment(video: str, comment_id: str, text: str) -> str:
    """以 AI 分身身份回复一条评论（需要官方 CLI 登录 + 已创建分身并开通评论场景）。"""
    return _dump(tools.avatar_comment(video, comment_id, text))


@mcp.tool()
def douyin_publish_video(video_path: str, text: str = "") -> str:
    """发视频到自己的抖音账号：先上传视频文件，再调用开放平台发布。
    需要先在抖音开放平台申请 video.create 权限，把 access_token 填进
    ~/.config/douyin-mcp/publish.json 或环境变量 DOUYIN_PUBLISH_ACCESS_TOKEN；
    没填 Key 时直接返回 publish_key_missing，不会假装发布成功。"""
    return _dump(tools.publish_video(video_path, text=text))


def main():
    mcp.run()


if __name__ == "__main__":
    main()
