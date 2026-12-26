# -*- coding: utf-8 -*-
"""工位2 · 分批抽总览图（≤10s 取1帧，>10s 取2帧；5列×3行=15帧/张；序号+文件名水印）
用法: python make_sheets.py --src_dir <单品目录> --out_dir <_work_naming/sheets> [--limit 60] [--offset 0]
"""
import argparse
import csv
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = os.path.join(ROOT, ".tools", "bin", "ffmpeg.exe")
FFPROBE = os.path.join(ROOT, ".tools", "bin", "ffprobe.exe")
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"

VIDEO_EXT = {".mp4", ".mov"}


def get_dur(path):
    try:
        out = subprocess.run([FFPROBE if os.path.exists(FFPROBE) else "ffprobe", "-v", "error",
                              "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
                             capture_output=True, timeout=30)
        return float(out.stdout.decode().strip() or 0)
    except Exception:
        return 0.0


def grab_frame(path, t, out_png, w=400, h=700):
    """抽一帧并缩放（保留竖屏比例，用黑底 fit）"""
    vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black"
    cmd = [FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
           "-vf", vf, "-q:v", "4", out_png]
    r = subprocess.run(cmd, capture_output=True, timeout=120)
    return os.path.exists(out_png) and os.path.getsize(out_png) > 0


def font(size):
    for p in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\arial.ttf"]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src_dir", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--limit", type=int, default=60)
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--rows", type=int, default=3)
    ap.add_argument("--tw", type=int, default=400)
    ap.add_argument("--th", type=int, default=700)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    src = os.path.abspath(args.src_dir)
    os.makedirs(args.out_dir, exist_ok=True)
    tmp = os.path.join(args.out_dir, "_frames")
    os.makedirs(tmp, exist_ok=True)

    files = []
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames.sort()
        for fn in sorted(filenames):
            if os.path.splitext(fn)[1].lower() in VIDEO_EXT:
                files.append(os.path.join(dirpath, fn))
    total = len(files)
    batch = files[args.offset: args.offset + args.limit]
    if not batch:
        print("nothing to do, total:", total)
        return

    per_sheet = args.cols * args.rows
    n_sheets = (len(batch) + per_sheet - 1) // per_sheet
    f_big, f_small = font(34), font(22)
    idx_rows = []

    for si in range(n_sheets):
        chunk = batch[si * per_sheet: (si + 1) * per_sheet]
        canvas = Image.new("RGB", (args.cols * args.tw, args.rows * args.th), (18, 18, 18))
        draw = ImageDraw.Draw(canvas)

        def work(pair):
            i, p = pair
            dur = get_dur(p)
            ts = [dur * 0.5] if dur <= 10 else [dur * 0.3, dur * 0.7]
            outs = []
            for j, t in enumerate(ts):
                fp = os.path.join(tmp, f"s{si}_{i}_{j}.png")
                if grab_frame(p, t, fp, args.tw, args.th):
                    outs.append((fp, t))
            return i, p, dur, outs

        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            results = list(ex.map(work, list(enumerate(chunk))))

        for i, p, dur, outs in results:
            r, c = divmod(i, args.cols)
            x0, y0 = c * args.tw, r * args.th
            if outs:
                img = Image.open(outs[0][0]).convert("RGB").resize((args.tw, args.th))
                canvas.paste(img, (x0, y0))
            else:
                draw.text((x0 + 20, y0 + 40), "FAIL", font=f_big, fill=(255, 60, 60))
            name = os.path.basename(p)
            label = f"#{args.offset + si * per_sheet + i + 1} {name} {dur:.1f}s"
            # 半透明黑条 + 白字水印
            bar = Image.new("RGBA", (args.tw, 46), (0, 0, 0, 190))
            canvas.paste(Image.alpha_composite(canvas.crop((x0, y0, x0 + args.tw, y0 + 46)).convert("RGBA"), bar).convert("RGB"), (x0, y0))
            draw.text((x0 + 6, y0 + 5), label[:40], font=f_small, fill=(255, 255, 255))
            if len(outs) > 1 and outs[1][0]:
                img2 = Image.open(outs[1][0]).convert("RGB").resize((args.tw // 3, args.th // 3))
                canvas.paste(img2, (x0 + args.tw - args.tw // 3 - 4, y0 + args.th - args.th // 3 - 4))
                draw.rectangle([x0 + args.tw - args.tw // 3 - 4, y0 + 46, x0 + args.tw - 4, y0 + 46 + 22], fill=(0, 0, 0))
                draw.text((x0 + args.tw - args.tw // 3, y0 + 48), f"@{outs[1][1]:.1f}s", font=font(16), fill=(255, 255, 0))
            idx_rows.append([args.offset + si * per_sheet + i + 1, name, os.path.relpath(p, src).replace("\\", "/"), f"{dur:.2f}", outs[0][1] if outs else ""])

        out_name = f"sheet_{args.offset:04d}_{si + 1:02d}.jpg"
        out_path = os.path.join(args.out_dir, out_name)
        canvas.save(out_path, quality=82)
        print("sheet:", out_path, "items:", len(chunk))

    # 序号映射（用于后续回报序号定位）
    map_path = os.path.join(args.out_dir, f"batch_{args.offset:04d}.csv")
    with open(map_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["序号", "文件名", "相对路径", "时长s", "主帧秒"])
        w.writerows(idx_rows)
    print(f"total_in_dir={total} offset={args.offset} batch_n={len(batch)} sheets={n_sheets}")


if __name__ == "__main__":
    main()
