#!/usr/bin/env python3
"""Read-only environment check for the three-station TikTok video workflow.

Run from the repository root:
    python3 scripts/check_env.py --station all
    python3 scripts/check_env.py --station 3

This script never installs anything and never imports the heavy packages.
"""
from __future__ import annotations

import argparse
import importlib.util
import platform
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STATIONS = {
    1: {
        "name": "工位 1 · 爆款拆解",
        "modules": ["PIL", "numpy", "scenedetect", "faster_whisper"],
        "any_of": [],
    },
    2: {
        "name": "工位 2 · 素材盘点",
        "modules": ["PIL", "numpy"],
        "any_of": [],
    },
    3: {
        "name": "工位 3 · 配音与混剪",
        "modules": ["PIL", "numpy", "faster_whisper", "edge_tts"],
        "any_of": [["pyJianYingDraft", "pyCapCut"]],
    },
}

PIP_HINT = {
    "PIL": "pillow",
    "numpy": "numpy",
    "scenedetect": "scenedetect[opencv]",
    "faster_whisper": "faster-whisper",
    "edge_tts": "edge-tts",
    "pyJianYingDraft": "pyjianyingdraft",
    "pyCapCut": "git+https://github.com/GuanYixuan/pyCapCut.git",
}

FONTS = ("BeVietnamPro-Bold.ttf", "BeVietnamPro-ExtraBold.ttf")


def has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="只读检查三工位工作流环境（不安装任何东西）")
    parser.add_argument("--station", choices=["1", "2", "3", "all"], default="all")
    args = parser.parse_args()

    ids = [1, 2, 3] if args.station == "all" else [int(args.station)]
    print("TikTok 视频剪辑 · 三工位工作流 — 环境自检（只读）")
    print(f"Python {platform.python_version()}  ·  {platform.system()}  ·  {sys.executable}")
    print(f"项目根目录: {ROOT}")

    missing: list[str] = []

    print("\n[系统工具]")
    for tool in ("ffmpeg", "ffprobe"):
        found = shutil.which(tool)
        if found:
            print(f"  OK       {tool}: {found}")
        else:
            print(f"  MISSING  {tool}")
            missing.append(tool)

    for station_id in ids:
        station = STATIONS[station_id]
        print(f"\n[{station['name']}]")
        for module in station["modules"]:
            if has_module(module):
                print(f"  OK       {module}")
            else:
                print(f"  MISSING  {module}   -> pip install {PIP_HINT.get(module, module)}")
                missing.append(module)
        for group in station["any_of"]:
            present = [m for m in group if has_module(m)]
            if present:
                print(f"  OK       任选其一: {', '.join(present)}")
            else:
                print(f"  MISSING  任选其一: {' / '.join(group)}")
                missing.append(" / ".join(group))

    if 3 in ids or args.station == "all":
        print("\n[字体 · 工位 3]")
        for name in FONTS:
            path = ROOT / "shared_scripts" / "fonts" / name
            if path.is_file() and path.stat().st_size > 1000:
                print(f"  OK       {path.relative_to(ROOT)}")
            else:
                print(f"  MISSING  {path.relative_to(ROOT)}")
                missing.append(name)
        print("  缺失字体时运行: python3 scripts/fetch_fonts.py")

    print()
    if missing:
        print(f"结论：还有 {len(set(missing))} 项缺失。按 docs/quickstart.md 只装当前工位所需的依赖。")
        return 1
    print("结论：当前所选工位环境已就绪。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
