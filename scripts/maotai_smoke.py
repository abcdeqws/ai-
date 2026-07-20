# -*- coding: utf-8 -*-
"""Minimal 贵州茅台 news + analysis smoke via project APIs/search (no AdsPower required)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
os.chdir(REPO)

from dotenv import load_dotenv

load_dotenv(REPO / ".env")

OUT = REPO / "logs" / "maotai_smoke.json"


def main() -> int:
    result = {"stock": "600519", "name": "贵州茅台", "steps": []}
    # 1) news via search service if available
    try:
        from src.search_service import SearchService

        svc = SearchService()
        news = svc.search("贵州茅台 最新消息", max_results=5)
        preview = []
        if isinstance(news, str):
            preview = [news[:300]]
        elif isinstance(news, list):
            for item in news[:5]:
                if isinstance(item, dict):
                    preview.append(
                        {
                            "title": str(item.get("title") or item.get("name") or "")[:120],
                            "url": str(item.get("url") or item.get("link") or "")[:200],
                        }
                    )
                else:
                    preview.append(str(item)[:120])
        result["steps"].append({"news": "ok", "count": len(preview), "preview": preview})
    except Exception as exc:
        result["steps"].append({"news": "fail", "error": f"{type(exc).__name__}: {exc}"})

    # 2) minimal LLM commentary (project chain), not full analyze pipeline
    try:
        from src.analyzer import GeminiAnalyzer
        from src.config import get_config

        cfg = get_config()
        analyzer = GeminiAnalyzer()
        text = analyzer.generate_text(
            "用不超过80字概述贵州茅台(600519)作为白酒龙头的基本面关注点，不要投资建议。",
            max_tokens=120,
            temperature=0.2,
        )
        result["steps"].append(
            {
                "llm": "ok" if text else "empty",
                "model": getattr(cfg, "litellm_model", ""),
                "preview": (text or "")[:200],
            }
        )
    except Exception as exc:
        result["steps"].append({"llm": "fail", "error": f"{type(exc).__name__}: {exc}"})

    # 3) AdsPower probe
    try:
        import urllib.request

        with urllib.request.urlopen("http://127.0.0.1:50325/status", timeout=2) as resp:
            body = resp.read().decode("utf-8", errors="replace")
        result["steps"].append({"adspower": "ok", "body": body[:200]})
    except Exception as exc:
        result["steps"].append(
            {
                "adspower": "unavailable",
                "error": f"{type(exc).__name__}: {exc}",
                "note": "Local API 50325 不可达，无法驱动 AdsPower Profile",
            }
        )

    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "steps"}, ensure_ascii=False))
    for step in result["steps"]:
        safe = {k: v for k, v in step.items() if k != "preview"}
        print(json.dumps(safe, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
