# CLI 与接入

## 全部命令

```sh
douyin-mcp login [--begin|--complete|--force]   # 官方 CLI 扫码登录
douyin-mcp browser-login [--headed] [--timeout N]  # 浏览器会话扫码登录
douyin-mcp status | logout | doctor
douyin-mcp hot [-n N] [--tab realtime|video|music|star]
douyin-mcp search <关键词> [-n N]
douyin-mcp video list [-n N]                     # 自己发布的作品
douyin-mcp video get <链接或数字ID>              # 任意公开视频详情
douyin-mcp video text <数字ID>                   # 作品文本提取
douyin-mcp comment list <视频链接或ID> [-n N]
douyin-mcp comment post <视频链接或ID> <正文>    # 本人身份发评论
douyin-mcp comment reply <视频链接或ID> <评论ID> <正文>
douyin-mcp user profile | likes | favorites | following
douyin-mcp user info <sec_uid或用户主页链接>
douyin-mcp history [video|live|comment] [-n N]
douyin-mcp feed [-n N]                           # 推荐流
douyin-mcp like <视频链接或ID>
douyin-mcp favorite <视频链接或ID>
douyin-mcp follow-author <视频链接或ID>
douyin-mcp mcp                                   # 启动 MCP 服务器（stdio）
douyin-mcp --version
```

全部命令输出 JSON 到 stdout；成功以 JSON 里的 `ok` 为准。

## MCP 接入

### Claude Desktop（claude_desktop_config.json）

```json
{
  "mcpServers": {
    "douyin-mcp": {
      "command": "/绝对路径/venv/bin/douyin-mcp",
      "args": ["mcp"]
    }
  }
}
```

### 通用 MCP 客户端（stdio）

```json
{
  "command": "douyin-mcp",
  "args": ["mcp"]
}
```

若 `douyin-mcp` 不在 PATH，用虚拟环境里的绝对路径，例如
`~/douyin-mcp/venv/bin/douyin-mcp`。配好后在客户端调一次
`douyin_login_status` 确认工具可用。

## MCP 工具清单（21 个）

登录与环境：`douyin_login_status`、`douyin_login_qr`、
`douyin_login_complete`、`douyin_logout`、`douyin_doctor`。
公开读取：`douyin_search`、`douyin_hot`、`douyin_video_info`、
`douyin_user_info`、`douyin_comments`。
自己账号：`douyin_my_videos`、`douyin_my_likes`、`douyin_my_favorites`、
`douyin_history`。
浏览器补充：`douyin_feed`、`douyin_comment`、`douyin_reply_comment`、
`douyin_like`、`douyin_favorite`、`douyin_follow_author`。
分身：`douyin_avatar_comment`（以 AI 分身身份回评）。
