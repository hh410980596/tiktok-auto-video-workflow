# -*- coding: utf-8 -*-
"""工位2 · 去死段无损导出精选片段（保留原帧率/分辨率，重新编码保证入出点精确）
用法: python export_clip.py --src <原片> --out <输出.MOV> --ss 0.0 --to 5.0 [--crop_top 0.08]
      crop_top: 从上边裁掉的比例(0~0.4)，用于 B 档裁掉顶部中文角标；默认 0 不裁
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = os.path.join(ROOT, ".tools", "bin", "ffmpeg.exe")
FFPROBE = os.path.join(ROOT, ".tools", "bin", "ffprobe.exe")
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"


def probe(path):
    out = subprocess.run([FFPROBE if os.path.exists(FFPROBE) else "ffprobe", "-v", "error",
                          "-print_format", "json", "-show_format", "-show_streams", path],
                         capture_output=True, timeout=60)
    d = json.loads(out.stdout.decode("utf-8", "ignore") or "{}")
    st = [s for s in d.get("streams", []) if s.get("codec_type") == "video"][0]
    w, h = int(st.get("width", 0)), int(st.get("height", 0))
    fps = st.get("avg_frame_rate") or st.get("r_frame_rate") or "30/1"
    rot = 0
    for sd in st.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"]))
    if not rot:
        rot = int(float((st.get("tags") or {}).get("rotate", 0) or 0))
    # ffmpeg 会自动应用 display matrix 旋转，输出为竖屏方向；按显示方向计算宽高
    if abs(rot) in (90, 270):
        w, h = h, w
    return w, h, fps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ss", type=float, required=True)
    ap.add_argument("--to", type=float, required=True)
    ap.add_argument("--crop_top", type=float, default=0.0)
    ap.add_argument("--crf", type=int, default=16)
    args = ap.parse_args()

    w, h, fps = probe(args.src)
    dur = args.to - args.ss
    if dur <= 0.05:
        print("ERR duration too short", file=sys.stderr)
        sys.exit(2)
    vf = []
    if args.crop_top > 0:
        hh = int(h * (1 - args.crop_top)) // 2 * 2
        ww = int(w * (1 - args.crop_top / 2)) // 2 * 2
        vf.append(f"crop={ww}:{hh}:{(w - ww)//2}:{int(h * args.crop_top)//2*2}")
    cmd = [FFMPEG, "-y", "-v", "error", "-ss", f"{args.ss:.3f}", "-i", args.src,
           "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", str(args.crf), "-preset", "fast",
           "-pix_fmt", "yuv420p", "-r", fps, "-an", "-movflags", "+faststart", args.out]
    if vf:
        cmd[cmd.index("-c:v"):cmd.index("-c:v")] = ["-vf", ",".join(vf)]
    r = subprocess.run(cmd, capture_output=True, timeout=600)
    if r.returncode != 0 or not os.path.exists(args.out):
        print("ERR export:", r.stderr.decode("utf-8", "ignore")[:300], file=sys.stderr)
        sys.exit(1)
    # 实际时长
    out = subprocess.run([FFPROBE if os.path.exists(FFPROBE) else "ffprobe", "-v", "error",
                          "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", args.out],
                         capture_output=True, timeout=60)
    d = round(float(out.stdout.decode().strip() or dur), 2)
    print(f"OK {os.path.basename(args.out)} dur={d}s src={os.path.basename(args.src)} ss={args.ss} to={args.to} crop_top={args.crop_top}")


if __name__ == "__main__":
    main()
