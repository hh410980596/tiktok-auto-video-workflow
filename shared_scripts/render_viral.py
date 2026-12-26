# -*- coding: utf-8 -*-
"""工位3 · 出口B：FFmpeg 本地无头直出 1080x1920 @30fps MP4（字幕烧录 Be Vietnam Pro）
用法: python render_viral.py --spec <job_spec.json> [--draft] [--out <输出.mp4>]
      --draft: 出 360x640 @15fps 小代理片审片（约2MB）
硬红线: speed<1.0 仅允许 60fps 实拍素材；24/30fps 必须 speed>=1.0（本脚本会校验）
"""
import argparse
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

FONT = os.path.join(ROOT, "shared_scripts", "fonts", "BeVietnamPro-ExtraBold.ttf")
if not os.path.exists(FONT):
    FONT = os.path.join(ROOT, "shared_scripts", "fonts", "BeVietnamPro-Bold.ttf")

W, H = 1080, 1920


def probe(path):
    r = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height,r_frame_rate",
                        "-show_entries", "format=duration", "-of", "json", path],
                       capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    st = d["streams"][0]
    fps = st.get("r_frame_rate", "30/1")
    if "/" in fps:
        n, dn = fps.split("/")
        fps = float(n) / float(dn or 1)
    else:
        fps = float(fps)
    return {"w": int(st["width"]), "h": int(st["height"]), "fps": fps,
            "dur": float(d["format"]["duration"])}


def font_escape(p):
    # ffmpeg filter 路径转义：Windows 盘符冒号需转义，反斜杠换 / 
    return p.replace("\\", "/").replace(":", "\\:")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    spec = json.load(open(args.spec, encoding="utf-8"))
    root = os.path.dirname(os.path.dirname(os.path.abspath(args.spec)))
    batch_dir = os.path.dirname(root)
    out_dir = os.path.join(batch_dir, "成片")
    os.makedirs(out_dir, exist_ok=True)
    out_mp4 = args.out or os.path.join(out_dir, f"{spec.get('job_id','job')}{'_draft' if args.draft else ''}.mp4")

    W_, H_, FPS = (360, 640, 15) if args.draft else (1080, 1920, 30)

    # ---- 检查 + 收集输入 ----
    shots = spec["shots"]
    for s in shots:
        if not os.path.isabs(s["src"]):
            s["src"] = os.path.join(os.path.dirname(os.path.dirname(root)), s["src"])
        if not os.path.exists(s["src"]):
            raise SystemExit("missing src: " + s["src"])
        info = probe(s["src"])
        speed = float(s.get("speed", 1.0))
        if speed < 1.0 and info["fps"] < 59.5:
            raise SystemExit(f"帧率红线：{s['src']} 仅 {info['fps']:.1f}fps，禁止 speed<1.0")
        s["_info"] = info

    audio_segs = spec.get("audio", {}).get("segments", [])
    subs = spec.get("subs", [])

    # ---- 构建 filter_complex ----
    inputs = []
    fc = []
    n_in = 0
    # 视频输入
    for s in shots:
        inputs += ["-i", s["src"]]
        s["_in"] = n_in
        n_in += 1
    # 音频输入
    for a in audio_segs:
        inputs += ["-i", os.path.join(os.path.dirname(os.path.dirname(root)), a["path"]) if not os.path.isabs(a["path"]) else a["path"]]
        a["_in"] = n_in
        n_in += 1

    # 视频：每镜裁切填满 9:16 -> fps -> 时长 -> 拼接
    vf_parts = []
    for i, s in enumerate(shots):
        dur = float(s["dur"])
        ss = float(s["ss"])
        # 9:16 cover 裁切: 先 scale 到 cover 再 crop 中心
        vf = (f"[{s['_in']}:v]trim=start={ss:.3f}:end={ss+dur:.3f},setpts=PTS-STARTPTS,"
              f"scale={W_}:{H_}:force_original_aspect_ratio=increase,crop={W_}:{H_},"
              f"fps={FPS},trim=duration={dur:.3f},setpts=PTS-STARTPTS[v{i}]")
        vf_parts.append(vf)

    # 音频：按时间线顺序排列（避免 amix 默认 normalize 把各段按 1/N 衰减导致前后响度不一致）
    # 做法：每段 = [静音gap] + [该段音频]，再 concat 成一条连续轨，最后统一 loudnorm。
    total_dur = max(s["t0"] + s["dur"] for s in shots)
    audio_segs_sorted = sorted(audio_segs, key=lambda a: float(a["t0"]))
    af_parts = []
    acat_in = ""
    cur_t = 0.0
    for j, a in enumerate(audio_segs_sorted):
        t0 = float(a["t0"])
        dur = float(a["dur"])
        gap = round(t0 - cur_t, 3)
        if gap > 0.001:
            af_parts.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{gap:.3f},asetpts=PTS-STARTPTS[g{j}]")
            acat_in += f"[g{j}]"
        af_parts.append(f"[{a['_in']}:a]aformat=sample_rates=48000:channel_layouts=stereo,"
                        f"atrim=0:{dur:.3f},asetpts=PTS-STARTPTS[s{j}]")
        acat_in += f"[s{j}]"
        cur_t = t0 + dur
    tail = round(total_dur - cur_t, 3)
    if tail > 0.001:
        af_parts.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{tail:.3f},asetpts=PTS-STARTPTS[gt]")
        acat_in += "[gt]"
    n_concat = len(audio_segs_sorted) * 2 + (2 if tail > 0.001 else 1) - 1
    # 统计实际拼接的片段数
    n_parts = acat_in.count("[g") + acat_in.count("[s")
    af_parts.append(f"{acat_in}concat=n={n_parts}:v=0:a=1[aall]")
    # 统一响度：先静态增益到目标（各段同源，无需动态 loudnorm 引起段间 pumping）
    # loudnorm 单遍 I=-16 LUFS, TP=-1.5
    af_parts.append("[aall]loudnorm=I=-16:TP=-1.5:LRA=11[aout]")

    # 视频拼接
    concat_in = "".join(f"[v{i}]" for i in range(len(shots)))
    vf_parts.append(f"{concat_in}concat=n={len(shots)}:v=1:a=0[vcat]")

    # 字幕烧录（drawtext 逐条 enable between + 居中底部安全区上方）
    sub_parts = []
    font_ff = font_escape(FONT)
    try:
        from PIL import ImageFont
        _pf = ImageFont.truetype(FONT, 40)
    except Exception:
        _pf = None

    def fit_fontsize(text, base_px, max_ratio=0.86):
        """按文本实际像素宽度自适应字号，绝不超出画布安全宽度"""
        if _pf is None:
            return base_px
        w40 = _pf.getlength(text)
        if w40 <= 0:
            return base_px
        max_w = W_ * max_ratio
        # 字号线性：px = base * max_w / (w40 * base/40) = 40 * max_w / w40
        px = min(base_px, 40.0 * max_w / w40)
        return max(14, int(px))

    for k, sub in enumerate(subs):
        t0, t1 = float(sub["t0"]), float(sub["t1"])
        txt = sub["text"].replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\\\'").replace("%", "\\%")
        fs = fit_fontsize(sub["text"], int(W_ * 0.062))
        bw = max(2, int(fs * 0.12))
        sub_parts.append(
            f"drawtext=fontfile='{font_ff}':text='{txt}':fontcolor=white:fontsize={fs}:"
            f"borderw={bw}:bordercolor=black@0.9:"
            f"x=(w-text_w)/2:y=h*0.70:enable='between(t,{t0:.3f},{t1:.3f})'"
        )
    # 可选：钩子段「反常识大字」标题（job_spec.titles: [{t0,t1,text,size,color}]）
    for ti in spec.get("titles", []) or []:
        t0, t1 = float(ti["t0"]), float(ti["t1"])
        txt = ti["text"].replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\\\'").replace("%", "\\%")
        base_px = int(W_ * float(ti.get("size", 0.13)))
        fs = fit_fontsize(ti["text"], base_px, max_ratio=0.88)
        bw = max(2, int(fs * 0.10))
        col = ti.get("color", "FFE14D")
        sub_parts.append(
            f"drawtext=fontfile='{font_ff}':text='{txt}':fontcolor={col}:fontsize={fs}:"
            f"borderw={bw}:bordercolor=black@0.95:"
            f"x=(w-text_w)/2:y=h*{ti.get('y', 0.16)}:enable='between(t,{t0:.3f},{t1:.3f})'"
        )
    vf_parts.append("[vcat]" + ",".join(sub_parts) + "[vout]")

    fc = ";".join(vf_parts + af_parts)
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error"] + inputs + [
        "-filter_complex", fc, "-map", "[vout]", "-map", "[aout]",
        "-r", str(FPS), "-s", f"{W_}x{H_}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20" if args.draft else "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
        out_mp4
    ]
    print("running ffmpeg ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:], file=sys.stderr)
        raise SystemExit(1)
    print("OK ->", out_mp4, os.path.getsize(out_mp4) // 1024, "KB")


if __name__ == "__main__":
    main()
