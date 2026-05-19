"""LLM configuration for insurance flight check sandbox."""

import os

# API 配置
LLM_API_ENDPOINT = os.environ.get(
    "LLM_API_ENDPOINT",
    "https://api.example.com/v1/chat/completions"
)
LLM_API_KEY = os.environ.get("LLM_API_KEY", "dummy-key")
LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")

# 超时配置
LLM_REQUEST_TIMEOUT = 30  # 秒
LLM_CONNECT_TIMEOUT = 5   # 秒