# -*- coding: utf-8 -*-
"""工位3 · 出口A：把 job_spec_*.json 零重编码导出成可编辑剪映 5.9 草稿
用法: python export_jianying.py --spec <job_spec.json> --draft_root <DRAFT_ROOT> --app jianying
      [--draft_name <名称>] [--allow_replace]
说明:
  - 视频切片走 source_timerange(ss/dur) + speed；横屏素材自动 scale 填满竖屏画布(9:16)
  - 多语种配音轨逐段写入(来自 audio.segments 的 audio_tight.wav)
  - 多语种字幕逐行写入可编辑文字轨(Be Vietnam Pro, 位置避开 TikTok 底部/右侧 UI)
  - 只调用 pyJianYingDraft（国内剪映 5.9.x）；如 app=capcut 提示另用 pyCapCut
"""
import argparse
import json
import os
import sys

from pyJianYingDraft import (DraftFolder, ScriptFile, TrackSpec, TrackType, Timerange,
                             VideoSegment, AudioSegment, TextSegment, TextStyle, ClipSettings)
from pyJianYingDraft import TextBorder, TextShadow

FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "shared_scripts", "fonts")
FONT_PATH = os.path.join(FONT_DIR, "BeVietnamPro-ExtraBold.ttf")


def us(sec):
    return int(round(float(sec) * 1_000_000))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--draft_root", required=True)
    ap.add_argument("--app", default="jianying")
    ap.add_argument("--draft_name", default=None)
    ap.add_argument("--allow_replace", action="store_true")
    args = ap.parse_args()

    if args.app != "jianying":
        raise SystemExit("本脚本只处理国内剪映 5.9（app=jianying）；CapCut 出口走 pyCapCut 另行实现")

    spec = json.load(open(args.spec, encoding="utf-8"))
    job_id = spec.get("job_id", "job")
    draft_name = args.draft_name or f"{job_id}_剪映5.9"

    w, h = spec.get("resolution", [1080, 1920])
    fps = int(spec.get("fps", 30))
    root = os.path.dirname(os.path.dirname(os.path.abspath(args.spec)))  # 03_自动剪辑/<批次>
    proj_root = os.path.dirname(os.path.dirname(root))  # PROJECT_ROOT

    os.makedirs(args.draft_root, exist_ok=True)
    folder = DraftFolder(args.draft_root)
    script = folder.create_draft(draft_name, width=w, height=h, fps=fps,
                                 maintrack_adsorb=True, allow_replace=args.allow_replace)

    # ---------- 轨道 ----------
    t_video = script.append_track(TrackSpec(TrackType.video, name="main_video"))
    t_audio = script.append_track(TrackSpec(TrackType.audio, name="voice_vi"))
    t_text = script.append_track(TrackSpec(TrackType.text, name="subs_vi"))

    # ---------- 视频轨 ----------
    for s in spec.get("shots", []):
        src = s["src"]
        if not os.path.isabs(src):
            src = os.path.join(proj_root, src)
        if not os.path.exists(src):
            raise SystemExit(f"素材不存在: {src}")
        t0 = us(s["t0"])
        dur = us(s["dur"])
        ss = us(s.get("ss", 0.0))
        speed = float(s.get("speed", 1.0))
        # 素材(native) -> 画布(1080x1920)：等比放大到能覆盖画布(cover)，横屏会裁掉左右，竖屏直接铺满
        mw, mh = int(s.get("src_w", 1920)), int(s.get("src_h", 1080))
        # pyJianYingDraft 中 scale=1.0 表示素材以原始大小铺在画布上；要让高度撑满画布 => scale = h/mh 的相对倍数
        # 归一公式（按高度撑满且不变形）: scale = max(w/mw, h/mh) / (w/mw) 的通用写法：直接把素材长度单位换算成画布像素
        # 统一用「高度匹配画布」的缩放：scale = (h / mh) / (w / mw 归一) → 简化：scale = max(w/mw, h/mh) 当 mw>mh 时
        # 剪映里 scale=1.0 表示素材「等比适配画布」后的基准大小：
        #   横屏 1920x1080 在 1080x1920 画布 -> 基准宽=1080、高=607.5（上下留黑）
        #   要让高度撑满画布高 1920 -> scale = 1920 / 607.5 = (h/h?) 即 (h*?);
        #   通式: 基准高 = w * mh/mw  (按宽适配)；目标高 = h；scale = h / 基准高 = h*mw/(w*mh)
        if mw >= mh:
            scale = float(h) * float(mw) / (float(w) * float(mh))   # 1920*1920/(1080*1080)=3.162
        else:
            scale = max(1.0, float(h) / float(mh))
        clip = ClipSettings(scale_x=scale, scale_y=scale, transform_x=0.0,
                            transform_y=float(s.get("offset_y", 0.0)))
        seg = VideoSegment(src, Timerange(t0, dur),
                           source_timerange=Timerange(ss, dur), speed=speed,
                           volume=0.0, clip_settings=clip)
        script.add_segment(seg, t_video)

    # ---------- 音频轨 ----------
    for a in spec.get("audio", {}).get("segments", []):
        apath = a["path"]
        if not os.path.isabs(apath):
            apath = os.path.join(proj_root, apath)
        if not os.path.exists(apath):
            raise SystemExit(f"音频不存在: {apath}")
        aseg = AudioSegment(apath, Timerange(us(a["t0"]), us(a["dur"])), volume=1.0)
        script.add_segment(aseg, t_audio)

    # ---------- 字幕轨 ----------
    border = TextBorder(alpha=1.0, color=(0.0, 0.0, 0.0))

    def sub_size(text):
        """剪映字号(size)按字符数自适应：避免长行超宽（经验阈值 20/28/39 字符）"""
        n = len(text)
        if n <= 18:
            return 8.0
        if n <= 24:
            return 7.2
        if n <= 30:
            return 6.4
        return 5.8

    for sub in spec.get("subs", []):
        t0 = us(sub["t0"])
        t1 = us(sub["t1"])
        st = TextStyle(size=sub_size(sub["text"]), bold=True, color=(1.0, 1.0, 1.0), align=1,
                       auto_wrapping=True, max_line_width=0.86)
        seg = TextSegment(sub["text"], Timerange(t0, t1 - t0),
                          style=st, border=border,
                          clip_settings=ClipSettings(transform_y=-0.55))
        script.add_segment(seg, t_text)

    script.save()
    out_dir = os.path.join(args.draft_root, draft_name)
    print(json.dumps({"draft_root": args.draft_root, "draft_name": draft_name, "draft_dir": out_dir,
                      "shots": len(spec.get("shots", [])), "audio": len(spec.get("audio", {}).get("segments", [])),
                      "subs": len(spec.get("subs", []))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
