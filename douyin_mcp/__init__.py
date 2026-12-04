"""douyin-mcp：抖音 CLI + Skill + MCP 服务器。

底层优先复用抖音官方 douyin-open-cli（扫码授权、自己账号的作品/评论/
收藏/历史查询、AI 分身）；官方 CLI 没有的能力（公开搜索、热榜、任意公开
视频信息、本人身份点赞/评论/关注/收藏、推荐流）由本包的 public 模块
（tamnd/douyin-cli，可选依赖）与 browser 模块（Playwright + 系统 Chrome）
补充。凭据只存在用户本机 ~/.config/douyin-mcp/，绝不进仓库。
"""

__version__ = "0.1.0"
