#!/usr/bin/env python3
"""Download the two Be Vietnam Pro fonts used for Vietnamese subtitles and covers.

Source: https://github.com/google/fonts/tree/main/ofl/bevietnampro (SIL OFL).
Files land in shared_scripts/fonts/ and are ignored by git.
"""
from __future__ import annotations

import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "shared_scripts" / "fonts"

FONTS = {
    "BeVietnamPro-Bold.ttf": [
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/bevietnampro/BeVietnamPro-Bold.ttf",
        "https://raw.githubusercontent.com/google/fonts/main/ofl/bevietnampro/BeVietnamPro-Bold.ttf",
    ],
    "BeVietnamPro-ExtraBold.ttf": [
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/bevietnampro/BeVietnamPro-ExtraBold.ttf",
        "https://raw.githubusercontent.com/google/fonts/main/ofl/bevietnampro/BeVietnamPro-ExtraBold.ttf",
    ],
}


def looks_like_ttf(data: bytes) -> bool:
    return data[:4] in (b"\x00\x01\x00\x00", b"true", b"OTTO")


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": "tiktok-vn-auto-video-workflow/0.1"})
    with urlopen(request, timeout=60) as response:  # noqa: S310 - fixed public URLs
        return response.read()


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    failures = 0
    for name, urls in FONTS.items():
        target = DEST / name
        if target.is_file() and target.stat().st_size > 1000:
            print(f"SKIP  {target.relative_to(ROOT)} 已存在")
            continue
        for url in urls:
            try:
                data = fetch(url)
                if not looks_like_ttf(data):
                    raise ValueError(f"返回的不是 TTF ({len(data)} bytes)")
                target.write_bytes(data)
                print(f"OK    {target.relative_to(ROOT)}  {len(data):,} bytes")
                break
            except (URLError, TimeoutError, OSError, ValueError) as exc:
                print(f"WARN  {url} 失败: {exc}")
        else:
            failures += 1
            print(f"FAIL  {name} 没下载成功。可手动下载后放入 {DEST}。")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
