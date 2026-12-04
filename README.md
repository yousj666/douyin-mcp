# douyin-mcp

抖音 CLI + Skill + MCP 服务器三件套：一次安装，扫码登录，任何支持 MCP
（stdio）的 AI（Claude Desktop、Muse、Cherry Studio、Codex 等）都能直接
调工具操作抖音，不用再读文档。

- **登录只走扫码**：不碰手机号、短信验证码、密码。
- **底层优先官方**：复用抖音官方 `douyin-open-cli`（2026-12-03 发布，
  已验证 1.0.10）做扫码授权与自己账号的查询；官方没有的能力（公开搜索、
  热榜、本人身份点赞/评论/关注/收藏、推荐流）由公开读取与浏览器补充。
- **绝不编造数据**：未登录返回 `not_logged_in`，拿不到就返回真实错误原因。

## 开箱提示词（直接复制发给任何 AI）

### 中文

```text
请帮我安装并配置 douyin-mcp（抖音 CLI + Skill + MCP 服务器），让我能用 AI 操作自己的抖音账号。按以下步骤执行，不要跳过验证：

1. 环境检查：确认 Python 3.10+、git 已安装（`python3 --version`、`git --version`）。
2. 获取代码：`git clone https://github.com/yousj666/douyin-mcp.git`，进目录后创建虚拟环境并安装依赖：`python3 -m venv venv && venv/bin/pip install -r requirements.txt`（Windows 用 `venv\Scripts\pip`）。再安装本包：`venv/bin/pip install -e .`（Windows 用 `venv\Scripts\pip install -e .`）。
3. 安装抖音官方 CLI（本工具的底层）：按官方安装指南验证后安装——先读 https://lf-aihub.douyinpic.com/obj/developer/douyin-open-cli/douyin-open-cli-installation-guide.md ，再用官方 install.sh 安装（macOS/Linux）或 install.ps1（Windows），装完执行 `douyin-open-cli --version`，应输出版本号（如 1.0.10）。
4. 安装配套 Skill：把仓库里的 `skills/douyin-mcp/` 复制到 `~/.agents/skills/douyin-mcp/`（Windows：`%USERPROFILE%\.agents\skills\douyin-mcp\`）。
5. （可选）公开搜索/热榜需要 tamnd/douyin-cli：`go install github.com/tamnd/douyin-cli/cmd/douyin@latest`；没有 Go 可去 https://github.com/tamnd/douyin-cli/releases 下预编译包。没有它也能用，只是搜索/热榜不可用。
6. （可选）点赞/评论/关注/收藏需要浏览器：`venv/bin/pip install playwright`，并准备一个系统 Chrome/Chromium（Linux 可用 `which google-chrome chromium` 检查）。
7. 扫码登录：执行 `douyin-mcp login`，按提示用抖音 App「扫一扫」扫描终端给出的二维码图片，扫完按回车核对。只走扫码，不要问我要手机号、短信验证码或密码。
8. 验证装好了：依次执行 `douyin-mcp doctor`（应显示官方 CLI 已安装、版本号）、`douyin-mcp status`（应显示已登录）、`douyin-mcp hot -n 3`（应返回 3 条真实热榜）。三项都通过才算装好；哪项失败就把完整报错贴出来，不要编造成功。
9. 接入 MCP：在支持 MCP 的客户端（Claude Desktop / Muse / Cherry Studio 等）里加 stdio 配置，命令用 `douyin-mcp mcp`（或虚拟环境里的绝对路径 `.../venv/bin/douyin-mcp mcp`），配好后在客户端里调一次 `douyin_login_status` 确认工具可用。

注意：单次扫码登录官方称有效期 1 天，过期后重新执行 `douyin-mcp login` 扫码即可；不要把任何 token、cookie、二维码图片发到公开地方。
```

### English

```text
Please install and configure douyin-mcp (Douyin CLI + Skill + MCP server) so I can operate my own Douyin account with AI. Follow these steps and don't skip verification:

1. Check the environment: confirm Python 3.10+ and git are installed (`python3 --version`, `git --version`).
2. Get the code: `git clone https://github.com/yousj666/douyin-mcp.git`, then create a virtual environment and install dependencies: `python3 -m venv venv && venv/bin/pip install -r requirements.txt` (on Windows use `venv\Scripts\pip`). Then install the package: `venv/bin/pip install -e .` (on Windows `venv\Scripts\pip install -e .`).
3. Install the official Douyin CLI (the underlying layer): follow the official installation guide at https://lf-aihub.douyinpic.com/obj/developer/douyin-open-cli/douyin-open-cli-installation-guide.md — verify it first, then install with the official install.sh (macOS/Linux) or install.ps1 (Windows). After that run `douyin-open-cli --version`; it should print a version number (e.g. 1.0.10).
4. Install the bundled Skill: copy `skills/douyin-mcp/` from the repo to `~/.agents/skills/douyin-mcp/` (on Windows: `%USERPROFILE%\.agents\skills\douyin-mcp\`).
5. (Optional) Public search / hot list needs tamnd/douyin-cli: `go install github.com/tamnd/douyin-cli/cmd/douyin@latest`; without Go, grab a prebuilt binary from https://github.com/tamnd/douyin-cli/releases. Everything else works without it — only search / hot list will be unavailable.
6. (Optional) Like / comment / follow / favorite need a browser: `venv/bin/pip install playwright`, and have a system Chrome/Chromium ready (on Linux check with `which google-chrome chromium`).
7. Log in by QR code: run `douyin-mcp login`, scan the QR image it shows with the Douyin app's scanner, then press Enter to verify. QR-code login only — never ask me for a phone number, SMS code, or password.
8. Verify the installation: run `douyin-mcp doctor` (should show the official CLI installed with its version), `douyin-mcp status` (should show logged in), and `douyin-mcp hot -n 3` (should return 3 real hot-list items). Only when all three pass is the installation done; if any fails, paste the full error instead of claiming success.
9. Connect the MCP client: in any MCP-capable client (Claude Desktop / Muse / Cherry Studio, etc.), add a stdio config with the command `douyin-mcp mcp` (or the absolute path `.../venv/bin/douyin-mcp mcp`), then call `douyin_login_status` once in the client to confirm the tools work.

Note: one QR-code login is officially valid for 1 day; when it expires, just run `douyin-mcp login` and scan again. Never post any token, cookie, or QR image publicly.
```

## 快速开始

```sh
git clone https://github.com/yousj666/douyin-mcp.git
cd douyin-mcp
python3 -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/pip install -e .
```

一键安装（含官方 CLI 检查与 Skill 安装）：

```sh
bash scripts/install.sh
```

## 登录

```sh
douyin-mcp login            # 官方 CLI 扫码登录（自己账号的读 + 分身）
douyin-mcp browser-login    # 浏览器会话扫码登录（点赞/评论/关注/收藏用）
douyin-mcp status           # 同时报告两套登录态
douyin-mcp logout           # 退出（清官方授权 + 浏览器会话）
```

单次扫码官方称有效期 1 天，过期重扫即可。

## MCP 接入

Claude Desktop（`claude_desktop_config.json`）：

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

通用 stdio 客户端：命令 `douyin-mcp`，参数 `["mcp"]`。

## 工具清单（21 个 MCP 工具）

| 工具 | 说明 |
| --- | --- |
| `douyin_login_status` | 登录状态（官方授权 + 浏览器会话） |
| `douyin_login_qr` | 开始扫码登录，返回二维码图片路径 |
| `douyin_login_complete` | 核对扫码登录结果 |
| `douyin_logout` | 退出登录 |
| `douyin_doctor` | 环境自检 |
| `douyin_search` | 公开搜索视频与用户 |
| `douyin_hot` | 抖音热榜 |
| `douyin_video_info` | 任意公开视频信息 |
| `douyin_user_info` | 用户信息（sec_uid/链接，或 me 查自己） |
| `douyin_comments` | 视频评论列表 |
| `douyin_feed` | 推荐流（浏览器登录） |
| `douyin_comment` | 本人身份发评论（浏览器登录） |
| `douyin_reply_comment` | 本人身份回复评论（浏览器登录） |
| `douyin_like` | 本人身份点赞（浏览器登录） |
| `douyin_favorite` | 本人身份收藏（浏览器登录） |
| `douyin_follow_author` | 本人身份关注视频作者（浏览器登录） |
| `douyin_my_videos` | 自己发布的作品 |
| `douyin_my_likes` | 自己点赞过的作品 |
| `douyin_my_favorites` | 自己收藏的作品 |
| `douyin_history` | 观看/直播/评论历史 |
| `douyin_avatar_comment` | 以 AI 分身身份回评 |
| `douyin_publish_video` | 发视频（开放平台，需先填 Key） |

CLI 命令与之一一对应，见 `skills/douyin-mcp/references/cli.md`。

## 能力与边界

| 能力 | 后端 | 登录 |
| --- | --- | --- |
| 扫码登录、自己作品/评论/收藏/历史 | 官方 CLI 1.0.10 | 官方扫码 |
| 热榜、公开搜索、任意公开视频/用户/评论 | tamnd/douyin-cli（可选） | 无需登录 |
| 推荐流、本人身份点赞/评论/关注/收藏 | 浏览器（Playwright + 系统 Chrome） | 浏览器扫码 |
| 以 AI 分身身份回评 | 官方 CLI | 官方扫码 + 已建分身 |
| 发视频 | 开放平台 video.create | 开发者平台申请的 Key |

**官方 CLI 1.0.10 没有**：公开搜索、推荐流、本人身份点赞/评论/关注/
收藏、发视频。**本工具 v1 也不支持本人身份发私信**，不声称能发。

## 发视频（需先填 Key）

```sh
douyin-mcp publish ./video.mp4 --text "文案"
```

先去抖音开放平台 open.douyin.com 自建应用、申请 video.create（视频发布）
权限，把 access_token 填进 `~/.config/douyin-mcp/publish.json`
（JSON，字段 `access_token`，文件权限建议 600），或设置环境变量
`DOUYIN_PUBLISH_ACCESS_TOKEN`。没填 Key 时工具直接返回
`publish_key_missing` 并告诉你去哪里申请，不会假装发布成功。
官方 CLI 的扫码登录代替不了这个 Key（实测那张令牌调发视频接口会被回
`2190002 access_token无效`）。

**已知限制**：
- 机房/非中国 IP 下，公开搜索与公开视频信息可能被抖音反机器人墙挡住
  （空结果或 403），工具如实返回 `anti_bot_blocked`；家庭宽带下重试。
- 浏览器写操作的登录后链路尚未实测（需用户本人扫码后验证），工具返回
  抖音服务器原始回包，成功与否以回包为准。
- 官方 CLI 业务失败时退出码仍为 0，本工具以 JSON 的 `ok` 字段判断成功。

## 凭据与隐私

- 官方 CLI 授权由官方 CLI 自己管理；浏览器 profile 只存在
  `~/.config/douyin-mcp/profile/`（700）。
- 仓库里没有任何 token、cookie、手机号、二维码；`.gitignore` 已屏蔽
  配置与 profile 目录。
- 不要把 token、cookie、二维码图片打印、记录或发到公开地方。

## 验证状态（2026-12-04，沙箱实测）

- ✅ 官方 CLI：版本接口返回最新 1.0.10；install.sh 通读无可疑行为；
  安装包 SHA256 校验通过；`--version` 输出 1.0.10；未登录时 `auth status`
  返回 `credential_status: missing, logged_in: false`，`video list` /
  `user profile` 返回 `AUTH_REQUIRED`。
- ✅ 公开读取（tamnd，沙箱机房 IP）：`hot` 返回真实热榜；
  `search` 返回空、`video` 报 Http 403（反机器人墙，符合作者说明）。
- ✅ MCP 服务器：stdio 启动并列出 21 个工具；未登录时登录态工具返回
  `not_logged_in`（见 `scripts/smoke_test.py`）。
- ⏳ 未验证（需用户本人扫码后）：官方 CLI 扫码登录全链路、登录后全部
  读接口、浏览器写操作（点赞/评论/关注/收藏）与推荐流。
- 冒烟测试：`venv/bin/python scripts/smoke_test.py`（无需登录）。

## English

Douyin CLI + Skill + MCP server in one: install once, log in by scanning a
QR code with the Douyin app, and let any MCP-capable AI operate your Douyin
account. Login is QR-code only — no phone numbers, SMS codes, or passwords.

Install:

```sh
git clone https://github.com/yousj666/douyin-mcp.git
cd douyin-mcp
python3 -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/pip install -e .
```

Then install the official Douyin CLI (the underlying layer) following its
official guide, log in with `douyin-mcp login`, and verify with
`douyin-mcp doctor`, `douyin-mcp status`, `douyin-mcp hot -n 3`.
Connect any MCP client over stdio with the command `douyin-mcp mcp`.

See the copy-paste prompts above (Chinese and English) for the full
AI-executable setup steps. The bundled Skill lives in `skills/douyin-mcp/`.

## License

MIT. 本工具独立开发，与字节跳动、抖音无任何隶属、授权或背书关系。
The official CLI (`douyin-open-cli`) is ByteDance's; tamnd/douyin-cli is an
independent community project (Apache-2.0).
