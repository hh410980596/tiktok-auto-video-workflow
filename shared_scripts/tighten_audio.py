# -*- coding: utf-8 -*-
"""工位3 · 10ms RMS 掐气口 + Whisper(vi) 多语种词级强对齐/词边界断行字幕
用法: python tighten_audio.py --audio <xx.mp3|.wav> --out_dir <dir> --lang vi [--max_words 6]
输出: <out_dir>/audio_tight.wav、<out_dir>/audio_tight_meta.json
     meta 含 tight_dur、auto_subs（[{t0,t1,text,words}]，每行 4-7 个越南词，词边界断行）
"""
import argparse
import json
import os
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = os.path.join(ROOT, ".bin", "ffmpeg.exe")
if not os.path.exists(FFMPEG):
    FFMPEG = os.path.join(ROOT, "bin", "ffmpeg.exe")
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"

SR = 16000


def decode_to_mono(path, wav_path):
    cmd = [FFMPEG, "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-acodec", "pcm_s16le", wav_path]
    subprocess.run(cmd, check=True)
    with wave.open(wav_path, "rb") as w:
        n = w.getnframes()
        data = w.readframes(n)
    return np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0


def rms_trim(x, sr=SR, win_ms=10, thresh_rel=0.035, pad_ms=40):
    """按 10ms 窗口能量掐头去尾与内部长静音；返回保留区间列表 + 紧致后的样本"""
    win = int(sr * win_ms / 1000)
    nwin = len(x) // win
    if nwin < 3:
        return [(0, len(x))], x
    env = np.sqrt(np.mean(x[: nwin * win].reshape(nwin, win) ** 2, axis=1) + 1e-12)
    peak = env.max()
    th = peak * thresh_rel
    voiced = env > th

    # 找语音首尾
    idx = np.where(voiced)[0]
    if len(idx) == 0:
        return [(0, len(x))], x
    s, e = idx[0], idx[-1] + 1

    # 合并内部静音间隔 < 120ms；保留 >=120ms 的停顿但最多压到 120ms
    gaps = []
    cur = None
    for i in range(s, e):
        if not voiced[i]:
            if cur is None:
                cur = [i, i + 1]
            else:
                cur[1] = i + 1
        else:
            if cur is not None:
                gaps.append(cur)
                cur = None
    if cur is not None:
        gaps.append(cur)

    keep = [True] * len(voiced)
    cap_win = int(120 / win_ms)
    for g0, g1 in gaps:
        gl = g1 - g0
        if gl > cap_win:
            # 截掉中间多余静音：只保留前 60ms + 后 60ms
            a = g0 + cap_win // 2
            b = g1 - cap_win // 2
            for i in range(a, b):
                keep[i] = False

    # 切片
    pieces = []
    runs = []
    rs = None
    for i in range(s, e):
        if keep[i]:
            if rs is None:
                rs = i
        else:
            if rs is not None:
                runs.append((rs, i))
                rs = None
    if rs is not None:
        runs.append((rs, e))

    out = []
    for r0, r1 in runs:
        a = max(0, r0 * win - int(sr * pad_ms / 1000))
        b = min(len(x), r1 * win + int(sr * pad_ms / 1000))
        out.append((a, b))
    y = np.concatenate([x[a:b] for a, b in out]) if out else x
    return out, y


def whisper_words(wav_path, lang="vi"):
    from faster_whisper import WhisperModel
    model_dir = os.path.join(ROOT, ".tools", "whisper-small")
    if os.path.isdir(model_dir):
        model = WhisperModel(model_dir, device="cpu", compute_type="int8")
    else:
        model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, info = model.transcribe(wav_path, language=lang, word_timestamps=True, vad_filter=False,
                                      condition_on_previous_text=False)
    words = []
    for seg in segments:
        for w in seg.words or []:
            t = (w.word or "").strip()
            if t:
                words.append({"t0": round(float(w.start), 3), "t1": round(float(w.end), 3), "w": t})
    return words


def split_lines(words, lo=4, hi=7, max_dur=3.2):
    """按空格词边界断行：每行 4-7 个越南词，且每条尽量不超过 max_dur 秒；句末标点优先断行"""
    lines = []
    cur = []
    for w in words:
        cur.append(w)
        joined = " ".join(x["w"] for x in cur)
        dur = cur[-1]["t1"] - cur[0]["t0"]
        ends_sentence = joined.rstrip().endswith((".", "!", "?", "…", ","))
        if (len(cur) >= hi) or (len(cur) >= lo and (dur >= max_dur or ends_sentence)):
            lines.append(cur)
            cur = []
    if cur:
        if lines and len(cur) < lo:
            lines[-1].extend(cur)
        else:
            lines.append(cur)
    out = []
    for ln in lines:
        txt = " ".join(x["w"] for x in ln)
        out.append({"t0": ln[0]["t0"], "t1": ln[-1]["t1"], "text": txt, "n_words": len(ln)})
    return out


def _norm(s):
    import unicodedata
    s = unicodedata.normalize("NFC", s.lower())
    return "".join(ch for ch in s if ch.isalnum())


def align_to_source(words, source_text):
    """Whisper vi 转写常有声调/同音错字（如 tã->tả, Yuebu->jubu）。
    字幕文本必须用 ab_scripts.json 的原词：按字数比例把 source 的词序列映射到 Whisper 词时间轴。
    返回替换了 w 的词列表（保持原时间戳）。"""
    src_tokens = [t for t in source_text.split() if t.strip()]
    if not src_tokens:
        return words
    # 按字符权重把 Whisper 词的时间区间累计，再把源词平均分配到同一总时长上
    if not words:
        return words
    t_start = words[0]["t0"]
    t_end = words[-1]["t1"]
    total_c = sum(len(_norm(t)) or 1 for t in src_tokens)
    total_dur = max(0.01, t_end - t_start)
    out = []
    acc = 0
    for t in src_tokens:
        c = len(_norm(t)) or 1
        a = t_start + total_dur * acc / total_c
        acc += c
        b = t_start + total_dur * acc / total_c
        out.append({"t0": round(a, 3), "t1": round(b, 3), "w": t, "src": True})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--lang", default="vi")
    ap.add_argument("--lo", type=int, default=4)
    ap.add_argument("--hi", type=int, default=7)
    ap.add_argument("--source_text", default=None, help="原词文本（用于修正 Whisper 转写错字，字幕用原词）")
    ap.add_argument("--skip_whisper", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    tmp_wav = os.path.join(args.out_dir, "_raw16k.wav")
    x = decode_to_mono(args.audio, tmp_wav)
    runs, y = rms_trim(x)

    # 写紧致 wav
    tight_wav = os.path.join(args.out_dir, "audio_tight.wav")
    with wave.open(tight_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    tight_dur = round(len(y) / SR, 3)

    meta = {"audio": args.audio, "tight_wav": tight_wav, "tight_dur": tight_dur,
            "raw_dur": round(len(x) / SR, 3),
            "kept_runs_sec": [[round(a / SR, 3), round(b / SR, 3)] for a, b in runs],
            "auto_subs": []}

    if not args.skip_whisper:
        words = whisper_words(tight_wav, args.lang)
        if args.source_text:
            words = align_to_source(words, args.source_text)
        lines = split_lines(words, args.lo, args.hi)
        meta["auto_subs"] = lines
        meta["words"] = words
        meta["n_words"] = len(words)

    meta_path = os.path.join(args.out_dir, "audio_tight_meta.json")
    json.dump(meta, open(meta_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({"tight_dur": tight_dur, "raw_dur": meta["raw_dur"], "subs": len(meta["auto_subs"]),
                      "words": meta.get("n_words", 0)}, ensure_ascii=False))
    os.remove(tmp_wav)


if __name__ == "__main__":
    main()
