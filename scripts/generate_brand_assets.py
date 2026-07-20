# -*- coding: utf-8 -*-
"""Generate RuyiDailyStockAnalysis / 如意金股 brand assets."""
from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VI = ROOT / "docs" / "assets" / "dsa_vi"
WEB = ROOT / "apps" / "dsa-web" / "public" / "brand"
SIZES = [16, 32, 48, 64, 128, 180, 256, 512]


def write_png(path: Path, width: int, height: int, rgba_rows: list[bytes]) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + row for row in rgba_rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    path.write_bytes(data)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def paint_icon(size: int, *, dark: bool) -> list[bytes]:
    # Professional finance mark: ascending path + ruyi cloud tip.
    bg = (15, 23, 42, 255) if dark else (248, 250, 252, 255)
    ink = (56, 189, 248, 255) if dark else (14, 116, 144, 255)  # cyan/teal
    accent = (251, 191, 36, 255)  # gold
    fill = (30, 41, 59, 255) if dark else (226, 232, 240, 255)

    px = [[bg for _ in range(size)] for _ in range(size)]
    cx = cy = size / 2
    r = size * 0.46

    def setp(x: int, y: int, color):
        if 0 <= x < size and 0 <= y < size:
            px[y][x] = color

    def disk(x0: float, y0: float, rad: float, color, soft=1.2):
        for y in range(int(y0 - rad - 2), int(y0 + rad + 3)):
            for x in range(int(x0 - rad - 2), int(x0 + rad + 3)):
                d = math.hypot(x + 0.5 - x0, y + 0.5 - y0)
                if d <= rad:
                    setp(x, y, color)
                elif d <= rad + soft:
                    t = (d - rad) / soft
                    base = px[y][x] if 0 <= y < size and 0 <= x < size else bg
                    setp(
                        x,
                        y,
                        tuple(int(lerp(color[i], base[i], t)) for i in range(4)),
                    )

    # Rounded square plate
    for y in range(size):
        for x in range(size):
            nx = (x + 0.5 - cx) / r
            ny = (y + 0.5 - cy) / r
            # squircle-ish mask
            if abs(nx) ** 3.2 + abs(ny) ** 3.2 <= 1:
                px[y][x] = fill

    # Ascending polyline (sparkline)
    pts = [
        (0.22, 0.68),
        (0.38, 0.58),
        (0.50, 0.62),
        (0.64, 0.40),
        (0.78, 0.28),
    ]
    thickness = max(1.2, size * 0.07)
    for i in range(len(pts) - 1):
        x1, y1 = pts[i][0] * size, pts[i][1] * size
        x2, y2 = pts[i + 1][0] * size, pts[i + 1][1] * size
        steps = max(size * 2, 20)
        for s in range(steps + 1):
            t = s / steps
            disk(lerp(x1, x2, t), lerp(y1, y2, t), thickness / 2, ink, soft=0.8)

    # Ruyi tip / AI node at peak
    tip_x, tip_y = pts[-1][0] * size, pts[-1][1] * size
    disk(tip_x, tip_y, max(1.5, size * 0.09), accent, soft=0.9)
    disk(tip_x - size * 0.08, tip_y + size * 0.02, max(1.0, size * 0.055), accent, soft=0.7)
    disk(tip_x + size * 0.03, tip_y - size * 0.07, max(1.0, size * 0.05), accent, soft=0.7)

    rows = []
    for y in range(size):
        row = b"".join(struct.pack("BBBB", *px[y][x]) for x in range(size))
        rows.append(row)
    return rows


ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" role="img" aria-label="如意金股">
  <defs>
    <linearGradient id="g" x1="18" y1="110" x2="110" y2="18" gradientUnits="userSpaceOnUse">
      <stop stop-color="#0E7490"/>
      <stop offset="1" stop-color="#38BDF8"/>
    </linearGradient>
  </defs>
  <rect width="128" height="128" rx="28" fill="#0F172A"/>
  <path d="M28 86 L48 72 L64 78 L84 48 L102 34" fill="none" stroke="url(#g)" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="102" cy="34" r="10" fill="#FBBF24"/>
  <circle cx="90" cy="38" r="6" fill="#FBBF24"/>
  <circle cx="106" cy="24" r="5.5" fill="#FBBF24"/>
</svg>
"""

LOGO_LIGHT_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 128" role="img" aria-label="如意金股 RuyiDailyStockAnalysis">
  <defs>
    <linearGradient id="g" x1="18" y1="110" x2="110" y2="18" gradientUnits="userSpaceOnUse">
      <stop stop-color="#0E7490"/>
      <stop offset="1" stop-color="#0284C7"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="128" height="128" rx="28" fill="#F1F5F9"/>
  <path d="M28 86 L48 72 L64 78 L84 48 L102 34" fill="none" stroke="url(#g)" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="102" cy="34" r="10" fill="#D97706"/>
  <circle cx="90" cy="38" r="6" fill="#D97706"/>
  <circle cx="106" cy="24" r="5.5" fill="#D97706"/>
  <text x="152" y="58" font-family="Segoe UI, PingFang SC, Microsoft YaHei, sans-serif" font-size="42" font-weight="700" fill="#0F172A">如意金股</text>
  <text x="152" y="98" font-family="Segoe UI, Arial, sans-serif" font-size="22" font-weight="500" fill="#64748B">RuyiDailyStockAnalysis</text>
</svg>
"""

LOGO_DARK_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 128" role="img" aria-label="如意金股 RuyiDailyStockAnalysis">
  <defs>
    <linearGradient id="g" x1="18" y1="110" x2="110" y2="18" gradientUnits="userSpaceOnUse">
      <stop stop-color="#0E7490"/>
      <stop offset="1" stop-color="#38BDF8"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="128" height="128" rx="28" fill="#0F172A"/>
  <path d="M28 86 L48 72 L64 78 L84 48 L102 34" fill="none" stroke="url(#g)" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="102" cy="34" r="10" fill="#FBBF24"/>
  <circle cx="90" cy="38" r="6" fill="#FBBF24"/>
  <circle cx="106" cy="24" r="5.5" fill="#FBBF24"/>
  <text x="152" y="58" font-family="Segoe UI, PingFang SC, Microsoft YaHei, sans-serif" font-size="42" font-weight="700" fill="#F8FAFC">如意金股</text>
  <text x="152" y="98" font-family="Segoe UI, Arial, sans-serif" font-size="22" font-weight="500" fill="#94A3B8">RuyiDailyStockAnalysis</text>
</svg>
"""


def write_ico(path: Path, png_map: dict[int, Path]) -> None:
    # Minimal ICO with embedded PNGs (Vista+ style)
    sizes = [16, 32, 48, 64, 128, 256]
    images = []
    for s in sizes:
        data = png_map[s].read_bytes()
        images.append((s, data))
    count = len(images)
    offset = 6 + count * 16
    out = bytearray()
    out += struct.pack("<HHH", 0, 1, count)
    payloads = []
    for s, data in images:
        w = 0 if s >= 256 else s
        h = 0 if s >= 256 else s
        out += struct.pack("<BBBBHHII", w, h, 0, 0, 1, 32, len(data), offset)
        payloads.append(data)
        offset += len(data)
    for data in payloads:
        out += data
    path.write_bytes(out)


def main() -> None:
    VI.mkdir(parents=True, exist_ok=True)
    WEB.mkdir(parents=True, exist_ok=True)
    (VI / "icon.svg").write_text(ICON_SVG, encoding="utf-8")
    (VI / "logo-light.svg").write_text(LOGO_LIGHT_SVG, encoding="utf-8")
    (VI / "logo-dark.svg").write_text(LOGO_DARK_SVG, encoding="utf-8")
    (WEB / "icon.svg").write_text(ICON_SVG, encoding="utf-8")
    (WEB / "logo-light.svg").write_text(LOGO_LIGHT_SVG, encoding="utf-8")
    (WEB / "logo-dark.svg").write_text(LOGO_DARK_SVG, encoding="utf-8")

    png_map: dict[int, Path] = {}
    for size in SIZES:
        rows = paint_icon(size, dark=True)
        p = VI / f"icon-{size}.png"
        write_png(p, size, size, rows)
        png_map[size] = p
        write_png(WEB / f"icon-{size}.png", size, size, rows)

    # light/dark wordmark previews as icon-only plates for favicon usage
    write_png(VI / "logo-light-mark.png", 128, 128, paint_icon(128, dark=False))
    write_png(VI / "logo-dark-mark.png", 128, 128, paint_icon(128, dark=True))

    write_ico(VI / "favicon.ico", png_map)
    write_ico(WEB / "favicon.ico", png_map)
    # also root public favicon
    write_ico(ROOT / "apps" / "dsa-web" / "public" / "favicon.ico", png_map)
    (ROOT / "apps" / "dsa-web" / "public" / "favicon.svg").write_text(ICON_SVG, encoding="utf-8")

    readme = """# 如意金股 Brand Kit (dsa_vi)

- 中文名：如意金股
- 英文名：RuyiDailyStockAnalysis
- 作者：张大鹏

## 设计取舍

从 3 个方向中选定「上升走势线 + 如意云头金点」：
1. ~~印章书法风~~：16px 难辨认
2. ~~AI 节点星座~~：金融辨识偏弱
3. **选用**：青色上升路径 + 金色如意节点，兼顾金融走势与如意意象，小尺寸仍可读

## 文件

- `icon.svg` / `logo-light.svg` / `logo-dark.svg`
- `favicon.ico`（含 16/32/48/64/128/256）
- `icon-{16,32,48,64,128,180,256,512}.png`

Web 副本：`apps/dsa-web/public/brand/`
"""
    (VI / "README.md").write_text(readme, encoding="utf-8")
    print("brand_assets_ok", VI)


if __name__ == "__main__":
    main()
