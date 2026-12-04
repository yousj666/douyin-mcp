# 写操作

写操作只在用户明确调用时执行，绝不自动发送；发之前核对目标与内容。

## 本人身份（浏览器，需浏览器登录）

在已登录的 douyin.com 标签页内用页内 fetch 发出，让页面自身的 JS 算
a_bogus 签名。工具返回抖音服务器的原始回包，`status_code == 0` 才算成功。

| 命令 / 工具 | 说明 |
| --- | --- |
| `comment post` / `douyin_comment` | 给视频发评论 |
| `comment reply` / `douyin_reply_comment` | 回复一条评论（传父评论 ID） |
| `like` / `douyin_like` | 点赞 |
| `favorite` / `douyin_favorite` | 收藏 |
| `follow-author` / `douyin_follow_author` | 关注视频作者（先解析作者 ID） |
| `feed` / `douyin_feed` | 推荐流（读） |

未登录返回 `not_logged_in`，并提示执行 `douyin-mcp browser-login`。
登录后链路尚未实测（需用户本人扫码后验证）：若服务器返回错误，
工具原样返回错误，不要把“已调用”等同于“已成功”，不要自动重试写入。

## 以 AI 分身身份回评（官方 CLI）

`douyin_avatar_comment`：调用官方 `avatar comment create`。
要求：已创建分身、已开通评论场景、票据含
`aweme_ai.avatar.openapi_comment` scope。分身只能回复已有评论，
不能直接发表评论（`level=1` 回一级评论，`level>=2` 回更深评论需
`parent_id`）。

## 发视频（开放平台，需先填 Key）

`publish` / `douyin_publish_video`：上传视频文件 + 调开放平台
`video/create` 发布。官方 CLI 1.0.10 没有发视频命令，扫码登录的令牌也
调不通发视频接口（实测回 `2190002 access_token无效`），必须先去抖音开放
平台 open.douyin.com 自建应用、申请 video.create 权限，把 access_token
填进 `~/.config/douyin-mcp/publish.json`（字段 `access_token`）或环境
变量 `DOUYIN_PUBLISH_ACCESS_TOKEN`。没填 Key 时工具返回
`publish_key_missing`，并告诉用户去哪里申请、填哪里，不会假装成功。

## 不支持的写操作

本工具 v1 不支持：本人身份发私信。不要声称能发。
