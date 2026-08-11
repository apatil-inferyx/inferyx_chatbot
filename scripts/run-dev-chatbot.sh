#!/usr/bin/env bash
set -euo pipefail

export FRAMEWORK_ROOT="${FRAMEWORK_ROOT:-/workspace/framework}"
export CHATBOT_PORT="${CHATBOT_PORT:-5005}"

cd /workspace
exec python3 scripts/dev_chatbot.py
