# shared_scripts

三工位共用的 Python 脚本与字体。

**v0.2.0 已收录 11 个核心脚本**（2026-12-26 从作者 WorkBuddy 导出中筛选）：

`index_media.py`、`make_sheets.py`、`fine_sheet.py`、`export_clip.py`、`tts_vi.py`、`tighten_audio.py`、`export_jianying.py`、`render_viral.py`、`qa_summary.py`、`make_cover.py`、`version_ledger.py`

- 每个脚本的作用 / 验证范围 / 已知限制：[docs/scripts.md](../docs/scripts.md)（**先看这个再用**）
- 最小 CLI 接口约定：[docs/script-contract.md](../docs/script-contract.md)
- Python 依赖：[requirements.txt](../requirements.txt)

## 约定

- 每个脚本必须支持合约里的最小 CLI 入参，先 `python -m py_compile <script.py>` 再跑真实数据。
- 重计算留在本地（0 Token）：Bash 只把精简摘要交给 Agent。
- 不要硬编码 API Key；从环境变量或项目外 `.env` 读取。
- 字体放 `shared_scripts/fonts/`：`BeVietnamPro-Bold.ttf` 与 `BeVietnamPro-ExtraBold.ttf`（[下载说明](fonts/README.md)）。

## 尚未收录 / 贡献方向

导出中未找到：`rename_batch.py`、`extract_sheets.py`、`two_pass_render.py`、`batch_render.py`、`mix_sfx.py`。
`build_variant.py`、`deliver_to_desktop.py`、`match_gap*.py` 等含旧批次硬编码路径，待通用化后再收。欢迎 PR。
