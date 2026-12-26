# -*- coding: utf-8 -*-
"""工位2 · 重点条细查：对候选条等间隔抽 N 帧并打秒数水印（默认6帧）
用法: python fine_sheet.py --src_dir <目录> --out_dir <目录> --clips "a.MOV,b.MOV" --frames 6
"""
import argparse
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = os.path.join(ROOT, ".tools", "bin", "ffmpeg.exe")
FFPROBE = os.path.join(ROOT, ".tools", "bin", "ffprobe.exe")
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"


def get_dur(path):
    try:
        out = subprocess.run([FFPROBE if os.path.exists(FFPROBE) else "ffprobe", "-v", "error",
                              "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
                             capture_output=True, timeout=30)
        return float(out.stdout.decode().strip() or 0)
    except Exception:
        return 0.0


def font(size):
    for p in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\arial.ttf"]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def grab(path, t, out_png, w=360, h=640):
    vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                    "-vf", vf, "-q:v", "3", out_png], capture_output=True, timeout=120)
    return os.path.exists(out_png) and os.path.getsize(out_png) > 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src_dir", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--clips", required=True)
    ap.add_argument("--frames", type=int, default=6)
    ap.add_argument("--tw", type=int, default=360)
    ap.add_argument("--th", type=int, default=640)
    args = ap.parse_args()

    src = os.path.abspath(args.src_dir)
    os.makedirs(args.out_dir, exist_ok=True)
    tmp = os.path.join(args.out_dir, "_frames")
    os.makedirs(tmp, exist_ok=True)

    clips = [c.strip() for c in args.clips.split(",") if c.strip()]
    f = font(26)
    for ci, name in enumerate(clips):
        # 允许传入相对子路径
        p = name if os.path.isabs(name) else os.path.join(src, name)
        if not os.path.exists(p):
            print("MISS:", p)
            continue
        dur = get_dur(p)
        if dur <= 0:
            print("NO_DUR:", p)
            continue
        n = args.frames
        ts = [dur * (i + 0.5) / n for i in range(n)]
        canvas = Image.new("RGB", (n * args.tw, args.th + 44), (16, 16, 16))
        d = ImageDraw.Draw(canvas)
        d.text((8, 8), f"{os.path.basename(p)}  dur={dur:.2f}s", font=f, fill=(255, 255, 255))
        def work(i):
            o = os.path.join(tmp, f"fine_{ci}_{i}.png")
            grab(p, ts[i], o, args.tw, args.th)
            return i, o
        with ThreadPoolExecutor(max_workers=n) as ex:
            rs = list(ex.map(work, range(n)))
        for i, o in rs:
            x = i * args.tw
            if os.path.exists(o):
                canvas.paste(Image.open(o).convert("RGB").resize((args.tw, args.th)), (x, 44))
            d.rectangle([x + 6, 50, x + 110, 88], fill=(0, 0, 0))
            d.text((x + 12, 54), f"{ts[i]:.2f}s", font=f, fill=(255, 255, 0))
        out = os.path.join(args.out_dir, f"fine_{ci + 1:02d}_{os.path.splitext(os.path.basename(p))[0]}.jpg")
        canvas.save(out, quality=82)
        print("fine:", out, f"dur={dur:.2f}")


if __name__ == "__main__":
    main()
