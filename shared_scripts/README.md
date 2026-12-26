# shared_scripts

这里放三工位共用的 Python 脚本与字体。

**当前仓库只有接口约定，没有内置实现。** 缺脚本时，按[脚本自举合约](../docs/script-contract.md)由当前工位的 Agent 现场生成最小实现；欢迎把你验证过的实现提 PR。

## 约定

- 每个脚本必须支持合约里的最小 CLI 入参，先 `python -m py_compile <script.py>` 再跑真实数据。
- 重计算留在本地（0 Token）：Bash 只把精简摘要交给 Agent。
- 不要硬编码 API Key；从环境变量或项目外 `.env` 读取。
- 字体放 `shared_scripts/fonts/`：`BeVietnamPro-Bold.ttf` 与 `BeVietnamPro-ExtraBold.ttf`（[下载说明](fonts/README.md)）。
- 脚本实现参考（社区待补）：`index_media.py`、`make_sheets.py`、`fine_sheet.py`、`tts_vi.py`、`tighten_audio.py`、`export_jianying.py`、`render_viral.py`、`qa_summary.py`、`make_cover.py`。
