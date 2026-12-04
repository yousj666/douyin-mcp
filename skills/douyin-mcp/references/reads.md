# 查询

## 自己账号（官方 CLI，需扫码登录）

| 命令 / 工具 | 说明 |
| --- | --- |
| `video list` / `douyin_my_videos` | 自己发布的作品（Count 1–30） |
| `video get` / `douyin_video_info` | 作品详情（自己的；公开视频走公开读取） |
| `video text` | 作品文本提取（high_quality_text） |
| `comment list` / `douyin_comments` | 作品评论（page-size 1–50） |
| `comment reply-list` | 评论的回复 |
| `user profile` | 自己资料 |
| `user likes` / `douyin_my_likes` | 自己点赞过的作品 |
| `user favorites` / `douyin_my_favorites` | 自己收藏的作品（时间单位微秒） |
| `user following` | 自己关注列表 |
| `user mutuals` | 互相关注用户 |
| `user follower-count` | 当前粉丝数 |
| `history video/live/comment` / `douyin_history` | 观看/直播/评论历史 |

注意：`user favorites` 的时间单位是微秒，`user likes` 与 `history video`
是毫秒，`user following` 是秒，不要混用。

## 公开读取（tamnd/douyin-cli，可选依赖，无需登录）

| 命令 / 工具 | 说明 |
| --- | --- |
| `hot` / `douyin_hot` | 热榜（tab：realtime/video/music/star） |
| `search` / `douyin_search` | 混合搜索（视频与用户） |
| `video get` / `douyin_video_info` | 任意公开视频详情 |
| `user info` / `douyin_user_info` | 任意公开用户资料（sec_uid 或主页链接） |
| `comment list` / `douyin_comments` | 任意公开视频的评论 |

公开读取用重写的 a_bogus 签名调 `www.douyin.com/aweme/v1/web/*`。
机房/非中国 IP 下除热榜外可能被反机器人墙挡住（空结果或 403），
工具返回 `anti_bot_blocked`，家庭宽带下重试。未装 tamnd 时返回
`public_cli_missing` 并给出安装方法。

## 推荐流（浏览器，需浏览器登录）

`douyin-mcp feed` / `douyin_feed`：走浏览器内 fetch 调
`/aweme/v1/web/channel/feed/`。未登录返回 `not_logged_in`。
