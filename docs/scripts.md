# 已收录脚本

2026-12-26，作者提供了 WorkBuddy 导出的脚本包 `tiktok-vn-scripts-export.zip`（159,665 bytes，SHA-256 `0e027800ed2a634aaed36b2b737eb2edbc289416c2a4d6f3a58925370186c66b`）。原包 53 个 `.py`，本次从中筛选 **11 个通用核心脚本**放入 `shared_scripts/`。

> 这 11 个脚本的默认语言是越南语（配音音色、Whisper 参数、字幕字体、示例文案等），但索引 / 抽图 / 渲染 / 质检等核心逻辑与语种无关。换语种 / 市场 / 品类请先看 [market-adaptation.md](market-adaptation.md)。

## 收录清单

| 脚本 | 工位 | 作用 |
|---|---|---|
| [index_media.py](../shared_scripts/index_media.py) | 2 | 全盘元数据索引 → `media_index.csv`（`ffprobe`，只读） |
| [make_sheets.py](../shared_scripts/make_sheets.py) | 2 | 分批总览图（5×3 拼图 + 序号 / 文件名水印 + batch csv） |
| [fine_sheet.py](../shared_scripts/fine_sheet.py) | 2 | 候选条等间隔抽 6 帧 + 秒数水印，选真动作入点 |
| [export_clip.py](../shared_scripts/export_clip.py) | 2 | 按 `--ss / --to` 去死段导出精选片段（`--crop_top` 可选） |
| [tts_vi.py](../shared_scripts/tts_vi.py) | 3 | edge-tts 越南语配音；单段或读取 `ab_scripts.json` 批量 |
| [tighten_audio.py](../shared_scripts/tighten_audio.py) | 3 | 10ms RMS 掐气口 + Whisper(`vi`) 词级对齐与词边界断行 |
| [export_jianying.py](../shared_scripts/export_jianying.py) | 3 | 出口 A：`job_spec` → 剪映 5.9 可编辑草稿 |
| [render_viral.py](../shared_scripts/render_viral.py) | 3 | 出口 B：FFmpeg 直出 + 字幕烧录 + `--draft` 审片 |
| [qa_summary.py](../shared_scripts/qa_summary.py) | 3 | 安全区抽帧拼图 + 黑帧 / 静音 / 音量检测 |
| [make_cover.py](../shared_scripts/make_cover.py) | 3 | 干净底帧 + Be Vietnam Pro 越南语封面 |
| [version_ledger.py](../shared_scripts/version_ledger.py) | 3 | 跨版本镜头复用台账 |

依赖见 [requirements.txt](../requirements.txt)；共享约定见 [script-contract.md](script-contract.md)，完整规则以[手册](workflow-playbook.md)为准。每个脚本的 `--help` 有完整参数说明。

## 最小 job_spec 结构

以下字段来自已收录脚本的代码，不是新增规范；字段以你本机的实现为准。

```jsonc
{
  "job_id": "demo_H1_C1",
  "resolution": [1080, 1920],
  "fps": 30,
  "shots": [
    {"t0": 0.0, "dur": 1.5, "src": "02_素材库/<批次>_精选/01_A_xxx.MOV",
     "ss": 0.8, "speed": 1.0, "src_w": 1080, "src_h": 1920, "label": "钩子"}
  ],
  "audio": {"segments": [
    {"t0": 0.0, "dur": 1.5, "path": "03_自动剪辑/<批次>/_work/audio/H1/audio_tight.wav"}
  ]},
  "subs": [{"t0": 0.2, "t1": 1.4, "text": "..."}],
  "titles": [{"t0": 0.0, "t1": 0.9, "text": "...", "size": 0.13, "color": "FFE14D", "y": 0.16}]
}
```

- `shots[].src` 与 `audio.segments[].path` 用相对路径时，按 `<PROJECT_ROOT>` 解析。
- `render_viral.py` 把成片写到 `03_自动剪辑/成片/`（不是 `<批次>/成片/`，这是当前实现的现状）；`--out` 可直接指定输出。
- `export_jianying.py` 读取的 `shots` 需要 `src / t0 / dur / ss / speed / src_w / src_h`；`speed` 只在剪映草稿出口使用。

## 已验证范围

- 原作者在 Windows（Python 3.13.14）的导出包曾记录 53/53 个 `.py` 通过 `py_compile`。
- 收录后又在 macOS（Python 3.13.7）做了：11/11 `py_compile` 通过；11/11 `--help` 可运行（先按 requirements 装依赖）。
- 用 ffmpeg 生成的 4 秒 540×960@60fps 合成素材跑通了：`index_media`、`make_sheets`、`fine_sheet`、`export_clip`、`tts_vi`（真实 edge-tts 合成）、`tighten_audio --skip_whisper`、`render_viral --draft` 与终版、`qa_summary --safe_zone --check_anomalies`、`make_cover`、`version_ledger`、`export_jianying`（临时安装 pyJianYingDraft 0.3.1 生成草稿文件）。
- **未验证**：`tighten_audio` 的 Whisper 转写 / 词级对齐（未下载模型）、真实 100GB+ 素材全链路、在剪映 5.9 客户端打开草稿、30/60fps 速度语义的实拍抽检。

## 与手册的已知差异 / 待办

> 这是从作者实际导出中如实整理的 当前现状；**先按下面这些限制使用，别把手册里的目标当成 100% 已实现**。

1. **成片帧率**：手册写 1080×1920 **@60fps**；`render_viral.py` 当前写死 **@30fps**（`--draft` 为 360×640@15fps），不读取 `job_spec.fps`。发布口径需统一。
2. **速度 / 裁切 / 调色尚未全接**：`render_viral.py` 只校验 `speed<1.0` 的 60fps 红线，并未把 `speed` 写进 FFmpeg 滤镜（不会真的慢放）；它只做 9:16 居中 cover 裁切，未读取 `crop_x / crop_y`；`grade`（亮度 / 对比度 / 饱和度）在当前两个出口里都未应用。`export_jianying.py` 的草稿会传 `speed`。
3. **CapCut 出口未实现**：`export_jianying.py --app capcut` 会直接退出；当前仅支持国内剪映 5.9.x（6.0+ 草稿加密）。
4. **口音未自动匹配**：`tts_vi.py` 不会根据 `ab_scripts.json` 的 `dialect` 自动选音色，需自行传 `--voice`（默认 `vi-VN-HoaiMyNeural`）。
5. **缺失脚本**：导出包中没有 `rename_batch.py`、`extract_sheets.py`、`two_pass_render.py`、`batch_render.py`、`mix_sfx.py`。`make_sheets / fine_sheet / export_clip` 可部分替代前两者的功能；批量渲染可用 `render_viral` 循环调用；`mix_sfx` 无对应实现。
6. **Windows 路径与字体**：脚本仍保留去死段（`.tools/bin/ffmpeg.exe` 等）和 Windows 字体路径的后备；macOS 能靠 PATH 的 `ffmpeg` 回退跑通，但 `make_sheets` / `fine_sheet` 的中文水印可能退回 Pillow 默认字体。`fetch_fonts.py` 已准备 Be Vietnam Pro。
7. **未收录的脚本**：`build_variant.py`、`deliver_to_desktop.py`、`match_gap.py`、`match_gap_all.py`、`make_sheets_any.py`，以及 `01_拆解与脚本/_work/`、`02_素材库/_audit_431/`、`.tmp/` 下的批次脚本，含具体竞品账号 / 视频 ID / 内部品类数据 / 旧批次硬编码路径，本次未公开；待抽干数据、改成通用参数后再议。
8. 手册提到的 `anti_dup` / `hflip` 去重开关、`two_pass` 二遍压缩等，在当前脚本中尚未实现。
