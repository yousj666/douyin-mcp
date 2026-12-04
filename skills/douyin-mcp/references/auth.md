# 认证

登录只走扫码，不碰手机号、短信验证码、密码。

## 两套独立登录态

| 登录态 | 用途 | 存储 |
| --- | --- | --- |
| 官方 CLI 授权 | 自己作品/评论/收藏/历史、分身回评 | 官方 CLI 自己管理（Linux 为用户文件，macOS Keychain） |
| 浏览器会话 | 推荐流、本人身份点赞/评论/关注/收藏 | `~/.config/douyin-mcp/profile/`（700） |

两套互不通用：`douyin-mcp login` 只登官方 CLI；`douyin-mcp browser-login`
只登浏览器会话。写操作需要浏览器会话，读自己账号需要官方授权。

## 官方 CLI 扫码登录

```sh
douyin-mcp login              # 交互式：发码 → 显示二维码路径 → 扫码后按回车核对
douyin-mcp login --complete   # 只核对扫码结果（二维码已展示过时用）
douyin-mcp login --force      # 强制重新授权
```

底层命令：`douyin-open-cli auth login --begin` 返回 `qr_image_path`、
`expires_at`、`retry_after_seconds`；`--complete` 轮询一次。`--begin`
返回 `status == "success"` 表示已有有效票据，直接复用，不用扫码。

## 浏览器会话扫码登录

```sh
douyin-mcp browser-login            # 无头浏览器出二维码（截图存 ~/.config/douyin-mcp/qr.png）
douyin-mcp browser-login --headed   # 显示浏览器窗口；遇到滑块验证码时自己拖
```

流程：打开 douyin.com → 点“登录” → 截二维码 → 轮询 sessionid Cookie
（最长 180 秒，可用 `--timeout` 改）。登录态以 sessionid Cookie 为准。

## 状态与退出

```sh
douyin-mcp status    # 同时报告官方授权与浏览器会话
douyin-mcp logout    # 清除官方授权 + 删掉浏览器 profile
douyin-mcp doctor    # 环境自检：官方 CLI 版本、公开工具、Chrome、登录态
```

## 有效期与续期

- 官方称单次扫码有效期 1 天；access token 过期时官方 CLI 会自动尝试续期，
  续期失败返回 `AUTH_REQUIRED`，此时重新扫码。
- 浏览器会话 Cookie 过期后写操作返回 `not_logged_in`，重新
  `douyin-mcp browser-login` 即可。
- 不要把退出当作排障手段；不要备份或传播被移除的凭据。
