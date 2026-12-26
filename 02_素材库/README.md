# 02_素材库 · 工位 2 产出区

> 进入本工位前，先读[完整手册](../docs/workflow-playbook.md)第 3 章。**原片只读**：绝不移动 / 改名 / 覆盖 `<RAW_MEDIA_ROOT>` 的原文件。

| 交接物 | 说明 |
|---|---|
| `media_index.csv` | 100GB+ 全盘轻量元数据索引（`index_media.py`，0 Token） |
| `<批次>_精选/` | 仅含去死段、无中文穿帮的 60fps 精选片段 |
| `<批次>_精选/素材清单.md` | 用 [templates/素材清单.template.md](../templates/素材清单.template.md) 填写 |
| `<批次>_精选/durs.json` | `{"01_A_挤泡泡特写_IMG3210.MOV": 6.42, ...}` |
| `补拍清单.md` | 用 [templates/补拍清单.template.md](../templates/补拍清单.template.md) 填写 |

- 次处理一个产品子目录；每批总览图 ≤ 50–80 条。
- A 档直接可用；B 档记录裁切；**C 档绝对不进精选库**。
- 产出默认被 `.gitignore` 忽略，别把原片或精选库推上 GitHub。
