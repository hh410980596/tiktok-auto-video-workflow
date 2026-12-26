# -*- coding: utf-8 -*-
"""工位3 · 质检：TikTok 安全区框线抽帧拼图 + 黑帧/静音异常检测
用法: python qa_summary.py --input_dir <成片目录> --sheet_dir <qa输出目录> --safe_zone --check_anomalies
输出:
  - <sheet_dir>/<name>_qa_sheet.jpg  带 TikTok 右侧按钮/底部文案安全区框线的抽帧拼图
  - <sheet_dir>/<name>_qa.json       时长/分辨率/黑帧段/静音段/平均音量
"""
import argparse
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = os.path.join(ROOT, "bin", "ffmpeg.exe")
FFPROBE = os.path.join(ROOT, "bin", "ffprobe.exe")
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"
if not os.path.exists(FFPROBE):
    FFPROBE = "ffprobe"

from PIL import Image, ImageDraw, ImageFont


def probe(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries",
                        "stream=width,height,r_frame_rate:format=duration",
                        "-of", "json", path], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), d.get("streams", [{}])[0])
    fps = v.get("r_frame_rate", "30/1")
    try:
        n, dn = fps.split("/")
        fps = float(n) / float(dn or 1)
    except Exception:
        fps = 30.0
    return {"w": int(v.get("width", 0)), "h": int(v.get("height", 0)), "fps": fps,
            "dur": float(d.get("format", {}).get("duration", 0))}


def detect_black(path, thresh=0.10, min_dur=0.5):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path, "-vf",
                        f"blackdetect=d={min_dur}:pic_th=0.98:pix_th={thresh}", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    segs = []
    for line in (r.stderr or "").splitlines():
        if "black_start" in line:
            try:
                a = float(line.split("black_start:")[1].split()[0])
                b = float(line.split("black_end:")[1].split()[0])
                segs.append([round(a, 3), round(b, 3)])
            except Exception:
                pass
    return segs


def detect_silence(path, noise="-40dB", min_dur=1.0):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path, "-af",
                        f"silencedetect=noise={noise}:d={min_dur}", "-vn", "-f", "null", "-"],
                       capture_output=True, text=True)
    segs = []
    cur = None
    for line in (r.stderr or "").splitlines():
        if "silence_start" in line:
            try:
                cur = float(line.split("silence_start:")[1].split()[0])
            except Exception:
                cur = None
        elif "silence_end" in line and cur is not None:
            try:
                b = float(line.split("silence_end:")[1].split()[0])
                segs.append([round(cur, 3), round(b, 3)])
            except Exception:
                pass
            cur = None
    return segs


def vol_stats(path):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    out = {}
    for line in (r.stderr or "").splitlines():
        if "mean_volume" in line:
            out["mean_db"] = float(line.split("mean_volume:")[1].split()[0])
        if "max_volume" in line:
            out["max_db"] = float(line.split("max_volume:")[1].split()[0])
    return out


def grab(path, t, w=360, h=640):
    tmp = os.path.join(os.path.dirname(path), f"_qa_{t:.2f}.png")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                    "-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black",
                    tmp], check=True)
    return Image.open(tmp).convert("RGB")


def draw_safe_zone(img, sx, sy):
    """在 360x640 缩略图上画 TikTok 安全区：
       右侧按钮列（x > 0.84w，y 0.45~0.80）、底部文案区（y > 0.86h）
       安全内容区：x 0.06~0.84, y 0.06~0.86 用绿框；危险区红框"""
    w, h = img.size
    d = ImageDraw.Draw(img)
    lw = 2
    # 绿色安全区
    d.rectangle([w * 0.06, h * 0.06, w * 0.84, h * 0.86], outline=(0, 220, 90), width=lw)
    # 右侧按钮区（红）
    d.rectangle([w * 0.84, h * 0.42, w * 0.98, h * 0.84], outline=(255, 60, 60), width=lw)
    # 底部文案区（红）
    d.rectangle([w * 0.05, h * 0.86, w * 0.80, h * 0.97], outline=(255, 60, 60), width=lw)
    try:
        f = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 11)
    except Exception:
        f = ImageFont.load_default()
    d.text((6, 4), "safe=green / UI=red", fill=(255, 255, 0), font=f)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input_dir", required=True, help="成片目录（mp4）")
    ap.add_argument("--sheet_dir", required=True)
    ap.add_argument("--safe_zone", action="store_true")
    ap.add_argument("--check_anomalies", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.sheet_dir, exist_ok=True)
    vids = sorted(glob.glob(os.path.join(args.input_dir, "*.mp4")))
    if not vids:
        raise SystemExit("no mp4 in " + args.input_dir)

    for v in vids:
        name = os.path.splitext(os.path.basename(v))[0]
        info = probe(v)
        dur = info["dur"]
        report = {"video": v, "info": info}
        if args.check_anomalies:
            report["black_segments"] = detect_black(v)
            report["silence_segments"] = detect_silence(v)
            report["volume"] = vol_stats(v)

        # 抽 8 帧拼 4x2
        n = 8
        ts = [dur * (i + 0.5) / n for i in range(n)]
        tw, th = 360, 640
        sheet = Image.new("RGB", (tw * 4, th * 2), (0, 0, 0))
        for i, t in enumerate(ts):
            try:
                im = grab(v, t, tw, th)
                if args.safe_zone:
                    im = draw_safe_zone(im, tw, th)
                sheet.paste(im, ((i % 4) * tw, (i // 4) * th))
            except Exception as e:
                print("grab fail", t, e, file=sys.stderr)
        out_jpg = os.path.join(args.sheet_dir, f"{name}_qa_sheet.jpg")
        sheet.save(out_jpg, quality=88)

        json.dump(report, open(os.path.join(args.sheet_dir, f"{name}_qa.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        print(json.dumps({"name": name, "dur": dur, "safe_sheet": out_jpg,
                          "anomalies": {"black": len(report.get("black_segments", [])),
                                        "silence": len(report.get("silence_segments", [])),
                                        "volume": report.get("volume")}}, ensure_ascii=False))

    # 清掉临时帧
    for f in glob.glob(os.path.join(args.input_dir, "_qa_*.png")):
        try:
            os.remove(f)
        except Exception:
            pass


if __name__ == "__main__":
    main()
