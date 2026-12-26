# -*- coding: utf-8 -*-
"""工位3 · 多语种封面（无字幕干净底帧 + Be Vietnam Pro 多语种标题字）
用法: python make_cover.py --video <成片.mp4> --line1 "<多语种1>" --line2 "<多语种2>" [--out <cover.jpg>] [--t <秒>]
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = os.path.join(ROOT, "bin", "ffmpeg.exe")
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"

from PIL import Image, ImageDraw, ImageFont

FONT_B = os.path.join(ROOT, "shared_scripts", "fonts", "BeVietnamPro-ExtraBold.ttf")
if not os.path.exists(FONT_B):
    FONT_B = os.path.join(ROOT, "shared_scripts", "fonts", "BeVietnamPro-Bold.ttf")


def grab_clean(video, t, out_png, w=1080, h=1920):
    """从成片抽一帧（若是带字幕的成片，优先挑字幕间隙；这里按传入时间抽）"""
    r = subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1",
                        "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}", out_png],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("grab frame failed: " + r.stderr[-500:])


def fit_font(text, max_w, base=110, path=FONT_B):
    f = ImageFont.truetype(path, base)
    w = f.getlength(text)
    if w <= max_w:
        return f, base
    sz = max(30, int(base * max_w / w))
    return ImageFont.truetype(path, sz), sz


def _hx(c):
    c = c.strip().lstrip("#")
    return "#" + c if len(c) in (6, 8) and all(ch in "0123456789abcdefABCDEF" for ch in c) else c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--line1", required=True)
    ap.add_argument("--line2", default="")
    ap.add_argument("--out", default=None)
    ap.add_argument("--t", type=float, default=7.2, help="抽帧时间（默认挑品类特写镜头）")
    ap.add_argument("--color", default="FFE14D", help="标题主色 hex（默认亮黄，可带可不带#）")
    ap.add_argument("--stroke", default="1A1A1A")
    args = ap.parse_args()

    out = args.out or os.path.splitext(args.video)[0] + "_cover.jpg"
    tmp_png = out + ".tmp.png"
    grab_clean(args.video, args.t, tmp_png)
    img = Image.open(tmp_png).convert("RGB")
    W, H = img.size
    d = ImageDraw.Draw(img)

    # 顶部压暗渐变条（提高标题可读性）
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for yy in range(0, int(H * 0.34)):
        a = int(150 * (1 - yy / (H * 0.34)))
        od.line([(0, yy), (W, yy)], fill=(0, 0, 0, a))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    d = ImageDraw.Draw(img)

    y = int(H * 0.07)
    for line, base, yoff in ((args.line1, 130, 0), (args.line2, 74, int(H * 0.015))):
        if not line:
            continue
        f, sz = fit_font(line, W * 0.86, base)
        # 描边 + 主色文字
        sw = max(4, sz // 12)
        for dx, dy in ((-sw, 0), (sw, 0), (0, -sw), (0, sw)):
            d.text(((W - f.getlength(line)) / 2 + dx, y + dy), line, font=f, fill=_hx(args.stroke))
        f2 = ImageFont.truetype(FONT_B, sz)
        d.text(((W - f.getlength(line)) / 2, y), line, font=f2, fill=_hx(args.color))
        y += sz + yoff + 10

    img.save(out, quality=92)
    try:
        os.remove(tmp_png)
    except Exception:
        pass
    print("cover ->", out, img.size)


if __name__ == "__main__":
    main()
