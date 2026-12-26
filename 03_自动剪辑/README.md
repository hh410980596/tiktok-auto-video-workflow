# 03_自动剪辑 · 工位 3 产出区

> 进入本工位前，先读[完整手册](../docs/workflow-playbook.md)第 4 章，并从**新的空白会话**开始。

每个批次放一个目录：

```text
03_自动剪辑/<批次>/
├── _work_cut/                 # 音频、job_spec_*.json、--draft 草稿、qa/ 安全区拼图
├── 成片/                      # 1080x1920 @60fps A/B 变体 MP4 + 封面
└── version_ledger.md          # 跨版本镜头复用率台账（模板：templates/version_ledger.template.md）
```

- 只读取工位 1 已过审的 `ab_scripts.json`、工位 2 的 `素材清单.md` / `durs.json` 与当前产品配置档。
- 绝不调用工位 2 未审核的 C 档中文穿帮原片。
- 先 `--draft` 审片，过「人工闸口 3」再批量渲染。
- 产出默认被 `.gitignore` 忽略。

模板：[templates/version_ledger.template.md](../templates/version_ledger.template.md)
