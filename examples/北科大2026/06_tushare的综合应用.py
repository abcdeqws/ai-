# -*- coding: utf-8 -*-
"""Tushare 综合应用示例（北科大 2026）。

功能：
1. 从环境变量 / .env 读取 TUSHARE_TOKEN（不打印 Token）
2. 拉取股票列表、单票日线、每日指标
3. 打印脱敏摘要，验证 Token 与接口可用性

用法：
    python examples/北科大2026/06_tushare的综合应用.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

try:
    from dotenv import load_dotenv

    load_dotenv(REPO_ROOT / ".env")
except Exception:
    pass


def _get_token() -> str:
    token = (os.getenv("TUSHARE_TOKEN") or "").strip()
    if token:
        return token
    key_file = REPO_ROOT / "tushare_token.txt"
    if key_file.is_file():
        return key_file.read_text(encoding="utf-8").strip()
    return ""


def main() -> int:
    token = _get_token()
    if not token:
        print("未配置 TUSHARE_TOKEN。")
        print("请到 https://tushare.pro 注册后，在个人中心复制 Token，写入项目 .env：")
        print("  TUSHARE_TOKEN=你的Token")
        print("注意：硅基流动 Key（sk- 开头）不能当作 Tushare Token 使用。")
        return 2

    print(f"[meta] token len={len(token)}（内容不显示）")

    try:
        import tushare as ts
    except ImportError:
        print("未安装 tushare，尝试使用项目内 HTTP 客户端…")
        from data_provider.tushare_fetcher import _TushareHttpClient

        api = _TushareHttpClient(token)
        basic = api.query(
            "stock_basic",
            fields="ts_code,symbol,name,area,industry,list_date",
            list_status="L",
        )
        print(f"stock_basic 行数: {len(basic)}")
        print(basic.head(5).to_string(index=False))
        daily = api.query(
            "daily",
            ts_code="000001.SZ",
            start_date="20240101",
            end_date="20240131",
        )
        print(f"000001.SZ daily 行数: {len(daily)}")
        print(daily.tail(5).to_string(index=False))
        print("结果: 成功（HTTP 客户端）")
        return 0

    ts.set_token(token)
    pro = ts.pro_api()

    basic = pro.stock_basic(
        exchange="",
        list_status="L",
        fields="ts_code,symbol,name,area,industry,list_date",
    )
    print(f"stock_basic 行数: {len(basic)}")
    print(basic.head(5).to_string(index=False))

    daily = pro.daily(ts_code="000001.SZ", start_date="20240101", end_date="20240131")
    print(f"000001.SZ daily 行数: {len(daily)}")
    print(daily.tail(5).to_string(index=False))

    try:
        ind = pro.daily_basic(ts_code="000001.SZ", start_date="20240101", end_date="20240131")
        print(f"000001.SZ daily_basic 行数: {len(ind)}")
        cols = [c for c in ["trade_date", "close", "pe", "pb", "turnover_rate"] if c in ind.columns]
        if cols:
            print(ind[cols].tail(3).to_string(index=False))
    except Exception as exc:
        print(f"daily_basic 跳过: {type(exc).__name__}: {exc}")

    print("结果: 成功（tushare SDK）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
