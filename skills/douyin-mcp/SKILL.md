---
name: douyin-mcp
description: 使用 douyin-mcp 操作抖音账号：扫码登录、查作品/评论/收藏/历史、公开搜索与热榜、以本人身份点赞/评论/关注/收藏、AI 分身回评。底层优先复用抖音官方 douyin-open-cli，官方没有的能力由公开读取与浏览器补充。用户问“装抖音工具”“接抖音 MCP”“扫码登录抖音”“帮我回抖音评论”时使用；不要用于其他平台。
---

# douyin-mcp

`douyin-mcp` 是抖音 CLI + Skill + MCP 服务器三件套：一次安装，扫码登录，
任何支持 MCP（stdio）的 AI（Claude Desktop、Muse、Cherry Studio、Codex 等）
都能直接调工具操作抖音，不用再读文档。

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

## 按任务读取

- 扫码登录、登录状态、退出：读 [认证](references/auth.md)。
- CLI 全部命令与 MCP 客户端配置：读 [CLI 与接入](references/cli.md)。
- 只读查询（作品、评论、用户、历史、搜索、热榜）：读 [查询](references/reads.md)。
- 写操作（本人身份点赞/评论/关注/收藏、分身回评）：读 [写操作](references/writes.md)。

## 能力与边界（诚实口径）

| 能力 | 后端 | 登录要求 |
| --- | --- | --- |
| 扫码登录、登录状态、退出 | 官方 CLI | — |
| 自己作品/点赞/收藏/关注列表、粉丝数 | 官方 CLI | 官方扫码 |
| 作品详情、作品文本提取 | 官方 CLI | 官方扫码 |
| 评论列表、回复列表 | 官方 CLI | 官方扫码 |
| 观看/直播/评论历史 | 官方 CLI | 官方扫码 |
| 热榜、公开搜索、任意公开视频/用户/评论 | 公开读取（tamnd，可选） | 无需登录 |
| 推荐流 | 浏览器 | 浏览器扫码 |
| 本人身份点赞/评论/回复/收藏/关注作者 | 浏览器 | 浏览器扫码 |
| 以 AI 分身身份回评 | 官方 CLI | 官方扫码 + 已建分身并开通评论场景 |

官方 CLI 1.0.10 没有的能力：公开搜索、推荐流、本人身份点赞/评论/关注/
收藏、发视频。发视频目前三方都未覆盖，不声称能发。

## 使用约定

- 全部命令与工具返回 JSON；成功看 `ok` 字段，不要只看退出码（官方 CLI
  业务失败时退出码仍为 0）。
- 未登录时工具返回 `{"ok": false, "error": {"code": "not_logged_in"}}`，
  不要编造数据、不要自动重新登录。
- 写操作只在用户明确调用工具时执行，绝不自动发送；发之前核对目标与内容。
- 官方 CLI 单次扫码官方称有效期 1 天；过期后重新扫码。不要把 token、
  cookie、二维码图片打印、记录或发到公开地方。
- 机房/非中国 IP 下，公开搜索与公开视频信息可能被抖音反机器人墙挡住
  （空结果或 403），工具会如实返回 `anti_bot_blocked`，家庭宽带下重试。
- 浏览器写操作的登录后链路尚未实测（需用户本人扫码后验证）：工具返回
  抖音服务器的原始回包，成功与否以回包为准，不要把“已调用”等同于“已成功”。
