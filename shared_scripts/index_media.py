# -*- coding: utf-8 -*-
"""工位2 · 全盘轻量元数据索引（只读原片，0 Token）
用法: python index_media.py --src_dir <RAW_MEDIA_ROOT> --out <02_素材库/media_index.csv>
"""
import argparse
import csv
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFPROBE = os.path.join(ROOT, ".tools", "bin", "ffprobe.exe")
if not os.path.exists(FFPROBE):
    FFPROBE = "ffprobe"

VIDEO_EXT = {".mp4", ".mov"}


def parse_fps(rate):
    try:
        if not rate:
            return 0.0
        if "/" in rate:
            a, b = rate.split("/")
            b = float(b)
            return round(float(a) / b, 3) if b else 0.0
        return round(float(rate), 3)
    except Exception:
        return 0.0


def probe(path):
    """返回 (rel_path, folder, size_mb, dur_sec, fps, width, height, rot)"""
    try:
        size_mb = round(os.path.getsize(path) / 1048576, 2)
    except OSError:
        size_mb = 0.0
    dur, fps, w, h, rot = 0.0, 0.0, 0, 0, 0
    try:
        cmd = [FFPROBE, "-v", "error", "-print_format", "json",
               "-show_format", "-show_streams", path]
        out = subprocess.run(cmd, capture_output=True, timeout=60)
        import json
        data = json.loads(out.stdout.decode("utf-8", "ignore") or "{}")
        fmt = data.get("format", {}) or {}
        try:
            dur = round(float(fmt.get("duration", 0) or 0), 3)
        except ValueError:
            dur = 0.0
        vstreams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
        if vstreams:
            st = vstreams[0]
            fps = parse_fps(st.get("avg_frame_rate") or st.get("r_frame_rate"))
            w = int(st.get("width", 0) or 0)
            h = int(st.get("height", 0) or 0)
            # 旋转元数据（手机竖拍），仅记录供参考
            rot = 0
            for sd in st.get("side_data_list", []) or []:
                if "rotation" in sd:
                    try:
                        rot = int(float(sd["rotation"]))
                    except Exception:
                        pass
            if not rot:
                try:
                    rot = int(float((st.get("tags") or {}).get("rotate", 0) or 0))
                except Exception:
                    rot = 0
            if abs(rot) == 90 and w > h:
                w, h = h, w
    except Exception as e:
        print("WARN probe fail:", path, e, file=sys.stderr)
    return size_mb, dur, fps, w, h, rot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src_dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    src = os.path.abspath(args.src_dir)
    files = []
    for dirpath, dirnames, filenames in os.walk(src):
        dirnames.sort()
        for fn in sorted(filenames):
            ext = os.path.splitext(fn)[1].lower()
            if ext in VIDEO_EXT:
                files.append(os.path.join(dirpath, fn))

    def work(p):
        rel = os.path.relpath(p, src).replace("\\", "/")
        folder = os.path.dirname(rel).replace("\\", "/") or "."
        size_mb, dur, fps, w, h, rot = probe(p)
        return [rel, folder, f"{size_mb:.2f}", f"{dur:.3f}", f"{fps:.3f}", w, h, rot]

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        rows = list(ex.map(work, files))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f)
        wr.writerow(["rel_path", "folder", "size_mb", "dur_sec", "fps", "width", "height", "rot"])
        wr.writerows(rows)

    # —— 只输出聚合摘要，不打印明细 ——
    agg = {}
    for r in rows:
        # 聚合到子目录（品类级 -> 二级子目录）
        parts = r[1].split("/")
        key = parts[0] if len(parts) == 1 else parts[0] + "/" + "/".join(parts[1:-1]) if len(parts) > 2 else "/".join(parts)
        a = agg.setdefault(key, [0, 0.0])
        a[0] += 1
        a[1] += float(r[2])
    total_n = sum(a[0] for a in agg.values())
    total_gb = sum(a[1] for a in agg.values()) / 1024.0
    print(f"扫描完成: {total_n} 条视频, 总计 {total_gb:.2f} GB")
    print("-" * 40)
    for k in sorted(agg):
        n, mb = agg[k]
        print(f"{k}  \t{n} 条 \t{mb/1024.0:.2f} GB")
    print("-" * 40)
    print(f"索引已写入: {args.out}")


if __name__ == "__main__":
    main()
