#!/bin/sh
# douyin-mcp 一键安装：本包 + 官方 CLI 检查 + Skill 安装。
# 官方 CLI 不会自动安装——先按官方指南验证后手动安装（见 README），
# 本脚本只检查它在不在。
set -eu
cd "$(dirname "$0")/.."

if ! command -v python3 >/dev/null 2>&1; then
  echo "需要 Python 3.10+" >&2; exit 1
fi

if [ ! -d venv ]; then
  python3 -m venv venv
fi
./venv/bin/pip install -r requirements.txt
./venv/bin/pip install -e .

if ./venv/bin/douyin-mcp doctor >/dev/null 2>&1; then
  echo "--- doctor ---"
  ./venv/bin/douyin-mcp doctor
else
  echo "doctor 执行失败，请看上方报错" >&2
fi

if command -v douyin-open-cli >/dev/null 2>&1 || [ -x "$HOME/.local/bin/douyin-open-cli" ]; then
  echo "官方 CLI 已安装：$(douyin-open-cli --version 2>/dev/null || "$HOME/.local/bin/douyin-open-cli" --version)"
else
  echo "注意：未找到官方 douyin-open-cli。请按 README 里的官方安装指南验证后安装，"
  echo "再执行 douyin-mcp login 扫码登录。"
fi

mkdir -p "$HOME/.agents/skills"
cp -R skills/douyin-mcp "$HOME/.agents/skills/douyin-mcp"
echo "Skill 已安装到 $HOME/.agents/skills/douyin-mcp/"
echo "下一步：douyin-mcp login 扫码登录，然后 douyin-mcp status 验证。"
