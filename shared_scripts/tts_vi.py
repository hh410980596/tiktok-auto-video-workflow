# -*- coding: utf-8 -*-
"""工位3 · 多语种配音（edge-tts）
用法: python tts_vi.py --text "<多语种>" --out <xx.mp3> [--voice vi-VN-HoaiMyNeural] [--rate +0%]
      python tts_vi.py --script <ab_scripts.json> --ids H1,B1,B2,C2 --out_dir <dir>
说明:
  - 默认北越女声 vi-VN-HoaiMyNeural；south 口音传 --voice vi-VN-NamMinhNeural（男）或保持 HoaiMy，
    本项目 dialect=south，edge-tts 多语种女声只有 HoaiMy，故 south 亦用 HoaiMy。
  - 文本原样传入，不做任何改写。多段模式按 --ids 逐段生成 <id>.mp3。
"""
import argparse
import asyncio
import json
import os
import sys

DEFAULT_VOICE = "vi-VN-HoaiMyNeural"
SOUTH_FALLBACK = "vi-VN-HoaiMyNeural"


def load_segments(script_path, ids, out_dir):
    data = json.load(open(script_path, encoding="utf-8"))
    pool = {}
    for k in ("hooks", "body", "ctas"):
        for it in data.get(k, []):
            pool[it["id"]] = it
    out = []
    for i in ids:
        if i not in pool:
            raise SystemExit(f"id not found in ab_scripts.json: {i}")
        out.append(pool[i])
    return out


async def synth(text, out_path, voice, rate):
    import edge_tts
    c = edge_tts.Communicate(text, voice, rate=rate)
    await c.save(out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--voice", default=None)
    ap.add_argument("--rate", default="+0%")
    ap.add_argument("--script", default=None, help="ab_scripts.json 路径，配合 --ids 批量")
    ap.add_argument("--ids", default="H1,B1,B2,C2")
    ap.add_argument("--out_dir", default=None)
    args = ap.parse_args()

    async def run():
        if args.text:
            if not args.out:
                raise SystemExit("--text 需要 --out")
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            await synth(args.text, args.out, args.voice or DEFAULT_VOICE, args.rate)
            print("tts:", args.out)
            return
        if not args.script or not args.out_dir:
            raise SystemExit("需要 --text/--out 或 --script/--ids/--out_dir")
        os.makedirs(args.out_dir, exist_ok=True)
        segs = load_segments(args.script, [x.strip() for x in args.ids.split(",") if x.strip()], args.out_dir)
        for s in segs:
            v = args.voice or DEFAULT_VOICE
            outp = os.path.join(args.out_dir, f"{s['id']}.mp3")
            await synth(s["vi_text"], outp, v, args.rate)
            print("tts:", s["id"], "->", outp, "|", len(s["vi_text"].split()), "words")

    asyncio.run(run())


if __name__ == "__main__":
    main()
