# 脚本自举合约（shared_scripts）

> 摘自[完整手册](workflow-playbook.md) 5.3 节。这里只约定最小 CLI 接口。**已收录 11 个核心脚本**（见 [scripts.md](scripts.md)），本页其余脚本仍可按下面接口由当前工位现场生成。

如果新电脑上 `<PROJECT_ROOT>/shared_scripts/` 为空（没有预先拷贝任何 `.py` 脚本），**当前工位 Agent 只需按下面约定的最小 CLI 接口现场生成本工位用到的脚本**，跑过 `python -m py_compile <script.py>` 后再对真实数据执行（不要生成其他工位的脚本）：

| 脚本名 | 所属工位 | 最小命令行入参约定 | 必须产出的输出与核心逻辑 |
|-|-|-|-|
| `index_media.py` | 工位 2 | `--src_dir <RAW_MEDIA_ROOT> --out <02_素材库/media_index.csv>` | 递归扫描 `.mp4/.mov`，调 `ffprobe` 提取 `rel_path, folder, size_mb, dur_sec, fps, width, height` 写入 CSV（**绝不加载图片、绝不打印全表到终端**） |
| `make_sheets.py` | 工位 2 | `--src_dir <某单品目录> --out_dir <_work_naming/sheets> [--limit 60] [--offset 0]` | 按批抽图（≤10s 取 1 帧，>10s 取 2 帧），5 列 15 帧/张拼成大图并打序号+文件名水印 |
| `fine_sheet.py` | 工位 2 | `--src_dir <目录> --out_dir <目录> --clips "a.MOV,b.MOV" --frames 6` | 对指定候选条等间隔抽 6 帧并打秒数水印，拼成细查图方便精准选入点 `ss` |
| `tts_vi.py` | 工位 3 | `--text "<越语>" --out <xx.mp3> [--voice vi-VN-HoaiMyNeural]` | 调用 `edge-tts` 生成目标语言配音（示例：越南语；后续可扩展读取 `ELEVENLABS_API_KEY` 环境变量） |
| `tighten_audio.py` | 工位 1/3 | `--audio <xx.mp3/.wav> --out_dir <dir> --lang vi` | 10ms RMS 掐死气口导出 `audio_tight.wav`，再调 Whisper (`language="vi"`) 按**空格 4–7 词边界**断行输出 `audio_tight_meta.json`（含 `tight_dur` 与 `auto_subs`） |
| `export_jianying.py` | 工位 3 | `--spec <job_spec.json> --draft_root <草稿箱路径> --app <capcut\|jianying> [--draft_name <名称>]` | 读 `job_spec.json`，零重编码直接生成可编辑多轨草稿（视频切片 `ss/dur/speed` + 目标语言配音轨 + 可编辑本地语言字幕轨；当前示例为越南语）写入 `<DRAFT_ROOT>` |
| `render_viral.py` | 工位 3 | `--spec <job_spec.json> [--draft]` | 读 `job_spec.json`，按 `speed`（60fps 才准 `<1.0`）、`crop_x/y`、`Be Vietnam Pro` 字幕烧录与 `yuv420p` 导出；加 `--draft` 先出 `360x640 @15fps` 小文件审片 |
| `qa_summary.py` | 工位 3 | `--input_dir <成片> --sheet_dir <qa> --safe_zone --check_anomalies` | 抽帧画上 TikTok UI 安全区框线，并检测黑帧与长静音异常 |
| `make_cover.py` | 工位 3 | `--video <成片.mp4> --line1 ... --line2 ...` | 优先用无字幕干净底帧叠加 `Be Vietnam Pro` 封面字（越南语示例）并同步归档 |

> **当前缺口**：作者导出中未找到 `rename_batch.py`、`extract_sheets.py`、`two_pass_render.py`、`batch_render.py`、`mix_sfx.py`；已在 [scripts.md](scripts.md) 中说明可替代方案与未实现功能。

## 使用建议

- 缺脚本时，**只为当前工位**生成它需要的那几个，不要把其他工位的重依赖带过来。
- 每个脚本先跑 `python -m py_compile <script.py>`，通过后再对真实数据执行。
- 写好的通用实现欢迎提 PR（请附最小测试 / 假数据示例，不要提交真实素材与密钥）。
- `job_spec_*.json` 的完整字段以你所用的 `render_viral.py` / `export_jianying.py` 约定为准；手册正文只约定了 `ss` / `dur` / `speed` / `crop_x` / `crop_y` 与本地语言字幕（示例：越南语）等要点。
