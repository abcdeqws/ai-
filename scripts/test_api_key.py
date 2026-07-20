# -*- coding: utf-8 -*-
"""测试硅基流动 / OpenAI-compatible API Key 是否可用。

用法:
    python scripts/test_api_key.py
    python scripts/test_api_key.py --project-chain

安全:
    - 从项目根目录 key.txt 或环境变量读取 Key
    - 不打印 Key 任何片段
    - 仅输出平台、模型、HTTP/业务结果
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

DEFAULT_BASE_URL = "https://api.siliconflow.cn/v1"
DEFAULT_MODEL = "deepseek-ai/DeepSeek-V3.2"
KEY_FILE = REPO_ROOT / "key.txt"


def _load_key() -> str:
    env_key = (
        os.getenv("LLM_SILICONFLOW_API_KEY", "").strip()
        or os.getenv("SILICONFLOW_API_KEY", "").strip()
    )
    if env_key:
        return env_key
    if KEY_FILE.is_file():
        return KEY_FILE.read_text(encoding="utf-8").strip()
    raise FileNotFoundError(
        "未找到 API Key：请在项目根目录放置 key.txt，或设置 LLM_SILICONFLOW_API_KEY"
    )


def _mask_meta(key: str) -> str:
    return f"len={len(key)} prefix=sk-***"


def test_direct_openai_compatible(
    *,
    api_key: str,
    base_url: str,
    model: str,
) -> dict:
    """最小直连验证：Chat Completions，不经业务分析流程。"""
    from openai import OpenAI

    client = OpenAI(api_key=api_key, base_url=base_url)
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": "只回复：pong"}],
        max_tokens=16,
        temperature=0,
    )
    content = (resp.choices[0].message.content or "").strip()
    return {
        "ok": bool(content),
        "platform": "siliconflow",
        "base_url": base_url,
        "model": model,
        "reply_preview": content[:40],
        "usage": {
            "prompt_tokens": getattr(resp.usage, "prompt_tokens", None),
            "completion_tokens": getattr(resp.usage, "completion_tokens", None),
        },
    }


def test_project_chain() -> dict:
    """走项目真实调用链：Config + GeminiAnalyzer.generate_text。"""
    from dotenv import load_dotenv

    load_dotenv(REPO_ROOT / ".env", override=True)
    from src.analyzer import GeminiAnalyzer
    from src.config import get_config

    # 强制重新加载配置
    get_config.cache_clear() if hasattr(get_config, "cache_clear") else None
    config = get_config()
    analyzer = GeminiAnalyzer()
    if not analyzer.is_available():
        return {
            "ok": False,
            "platform": "project_chain",
            "model": getattr(config, "litellm_model", "") or getattr(config, "gemini_model", ""),
            "error": "GeminiAnalyzer.is_available() == False（请检查 LLM 渠道配置）",
        }

    text = analyzer.generate_text(
        "只回复一个单词：pong",
        max_tokens=16,
        temperature=0,
    )
    model = getattr(config, "litellm_model", "") or getattr(config, "gemini_model", "")
    return {
        "ok": bool(text and str(text).strip()),
        "platform": "project_chain",
        "model": model,
        "channels": getattr(config, "llm_channels_raw", None)
        or os.getenv("LLM_CHANNELS", ""),
        "reply_preview": (str(text).strip()[:40] if text else ""),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="测试 API Key 是否可用（不回显 Key）")
    parser.add_argument(
        "--project-chain",
        action="store_true",
        help="走项目 GeminiAnalyzer.generate_text 真实调用链",
    )
    parser.add_argument(
        "--model",
        default=os.getenv("LLM_SILICONFLOW_MODELS", DEFAULT_MODEL).split(",")[0].strip()
        or DEFAULT_MODEL,
        help="直连测试使用的模型名",
    )
    parser.add_argument(
        "--base-url",
        default=os.getenv("LLM_SILICONFLOW_BASE_URL", DEFAULT_BASE_URL),
        help="OpenAI-compatible Base URL",
    )
    args = parser.parse_args()

    try:
        api_key = _load_key()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1

    print(f"[meta] key {_mask_meta(api_key)}")

    try:
        if args.project_chain:
            result = test_project_chain()
        else:
            result = test_direct_openai_compatible(
                api_key=api_key,
                base_url=args.base_url.rstrip("/"),
                model=args.model,
            )
    except Exception as exc:
        result = {
            "ok": False,
            "platform": "project_chain" if args.project_chain else "siliconflow",
            "model": args.model,
            "error": f"{type(exc).__name__}: {exc}",
        }

    # 绝不输出 Key
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
