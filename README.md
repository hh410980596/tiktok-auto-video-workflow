# TikTok 视频剪辑 · 三工位 AI 自动出片工作流

**爆款拆解 → 素材盘点 → 配音 / 自动混剪 / 安全区质检**

简体中文 | [English](README.en.md) · [完整手册](docs/workflow-playbook.md) · [快速开始](docs/quickstart.md) · [换市场指南](docs/market-adaptation.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

一套写给 AI Agent 的 TikTok 短视频生产规范。把 100GB+ 原片留在本地，用三个互不串台的工位，按约定文件接力完成拆解、盘点、配音、混剪与质检。

> **适用范围**：三工位骨架、素材盘点、草稿审片与安全区质检适用于 TikTok 短视频生产；当前完整工作示例是 **TikTok Shop 越南站 · 儿童护肤**。换市场 / 语种 / 品类，请按[换市场指南](docs/market-adaptation.md)替换本地化与合规模块。
>
> 适用于 Claude Code / Codex / Cursor / Gemini CLI / Antigravity 等 Agent，Windows 与 macOS 通用。
>
> **仓库现状（v0.3.0）**：规范 + 交接模板 + **11 个核心 Python 脚本**（[脚本清单与兼容性说明](docs/scripts.md)）。仍**不是一键出片的软件**；脚本有已记录的差异与限制。缺失的脚本可按 [脚本自举合约](docs/script-contract.md) 由 Agent 现场生成。

## 这是什么

这不是一句提示词，也不是一个黑盒软件。它把「本地 100GB+ 素材 + AI Agent + 专业剪辑流水线」拆成三个职责清晰的工位：

- **工位 1 · 爆款拆解**：拆 1–3 条对标爆款的结构 / 镜头 / 文案，产出《爆款镜头需求表》与 3 钩子 × 2 CTA 的合规本地语言 A/B 脚本（示例：越南语）。
- **工位 2 · 素材盘点**：为 100GB+ 原片建轻量索引，分批看图、A/B/C 防中文穿帮分级，去死段导出 60fps 精选库，并出精准补拍清单。
- **工位 3 · 配音与混剪**：本地语言配音与词级对齐字幕（示例：越南语）、6 份 `job_spec`、剪映 / CapCut 草稿或 FFmpeg 无头直出，再过安全区质检与封面。

三个工位在**三个独立 Agent 会话**里接力，用文件交接，不把原始素材和大 JSON 塞进上下文。

## 三工位总览

```mermaid
flowchart LR
    IN["输入：1–3 条对标爆款 + 产品卖点"] --> S1["工位 1 · 爆款拆解<br/>镜头需求表 · ab_scripts.json"]
    S1 --> S2["工位 2 · 素材盘点<br/>media_index · 精选库 · 补拍清单"]
    S2 --> S3["工位 3 · 配音 + A/B 混剪<br/>6 × job_spec · 草稿/成片"]
    S3 --> OUT["成片 · 封面 · 质检 · 版本台账"]
```

| 工位 | 输入 | 核心产出 | 不做 |
|---|---|---|---|
| 1 · 爆款拆解 | 1–3 条对标爆款 + 产品卖点 | `爆款镜头需求表.md`、`ab_scripts.json`、`vn_slang_bank.md` | 不碰素材，不做混剪渲染 |
| 2 · 素材盘点 | `<RAW_MEDIA_ROOT>`、工位 1 需求表 | `media_index.csv`、`<批次>_精选/`、`durs.json`、`补拍清单.md` | 不改脚本，不做最终成片 |
| 3 · 配音混剪 | 工位 1 / 2 交接物、产品配置档 | 6 份 `job_spec`、成片、封面、质检、`version_ledger.md` | 不改已过审脚本，不用 C 档素材 |

## 核心设计

- **100GB+ 素材防爆盘**：原片只读；先全盘元数据索引，再按每批 ≤ 50–80 条看总览图，只导出精选片段。
- **本地化（越南语示例）**：Whisper(`vi`)、4 道重构工序、南北越口音锁死、按越南语空格词边界断行（4–7 词 / 行）。
- **合规内建（示例：儿童护肤）**：医疗词 / 极限词 / 新生儿词红线；画面中文穿帮 A/B/C 分级；TikTok UI 安全区质检。
- **草稿先行**：先 `--draft` 360×640@15fps 审片，再批量渲染 1080×1920@60fps；24/30fps 素材禁止慢放。
- **双出口**：出口 A 生成剪映 5.9.x / CapCut 可编辑草稿；出口 B 纯本地无头批量直出。
- **越用越准**：每个产品独立建档 `config/product_profiles/<产品名>.md`，复盘反馈经用户确认后回写。

## 快速开始

1. 把本仓库 clone 到存有原片的那台电脑，把仓库目录当作 `<PROJECT_ROOT>`（原片留在 `<RAW_MEDIA_ROOT>`，不要搬进仓库）：

   ```bash
   git clone https://github.com/hh410980596/tiktok-auto-video-workflow.git
   ```
2. 先读 [完整手册](docs/workflow-playbook.md) 第 1 章「公共规范与目录契约」。
3. **每次只让一个 Agent 干一个工位**，分别新建对话。启动词（完整版见手册第 0 章）：

   - 工位 1：请先读 `docs/workflow-playbook.md`，本次你只担任【工位 1】，严格遵守职责边界和交接协议，不要执行其他工位。
   - 工位 2：请先读 `docs/workflow-playbook.md`，本次你只担任【工位 2】，严格遵守 100GB+ 防爆盘规则和 A/B/C 防穿帮分级，不要执行其他工位。
   - 工位 3：请先读 `docs/workflow-playbook.md`，本次你只担任【工位 3】，严格基于工位 1 和工位 2 的交接文件开工，不要执行其他工位。
4. 新电脑先跑 [环境自检](docs/quickstart.md)，确认后再按当前工位最小安装依赖。要装齐 11 个核心脚本的依赖，可执行 `pip install -r requirements.txt`。

## 仓库导航

| 文件 | 用途 |
|---|---|
| [docs/workflow-playbook.md](docs/workflow-playbook.md) | 完整手册（真源）：公共规范、三工位规则、合规红线、安装与脚本合约 |
| [docs/quickstart.md](docs/quickstart.md) | 环境自检、分平台安装、三个工位启动词 |
| [docs/script-contract.md](docs/script-contract.md) | `shared_scripts/` 的最小 CLI 自举合约 |
| [docs/scripts.md](docs/scripts.md) | 已收录的 11 个核心脚本、验证状态与已知限制 |
| [docs/market-adaptation.md](docs/market-adaptation.md) | 换市场 / 语种 / 品类时必须替换的模块与检查清单 |
| [requirements.txt](requirements.txt) | 核心脚本的 Python 依赖 |
| [docs/safety-and-compliance.md](docs/safety-and-compliance.md) | 合规与使用边界、版权 / 隐私 / 密钥提醒 |
| [templates/](templates/) | 镜头需求表、A/B 脚本、素材清单、补拍清单、产品配置档等模板 |
| [scripts/check_env.py](scripts/check_env.py) | 只读环境自检脚本 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 如何贡献脚本、模板、翻译与文档改进 |
| [SECURITY.md](SECURITY.md) | 安全漏洞与密钥泄露报告方式 |

## 目录结构

```text
<PROJECT_ROOT>/
├── docs/workflow-playbook.md       # 完整手册（真源）
├── docs/scripts.md                 # 已收录脚本 + 已知限制
├── docs/market-adaptation.md       # 换市场 / 语种 / 品类
├── templates/                      # 交接文件模板
├── requirements.txt                # 核心脚本依赖
├── scripts/check_env.py            # 环境自检（只读）
├── config/product_profiles/        # 分产品参数档
├── shared_scripts/                 # 11 个核心脚本 + fonts/
├── 01_拆解与脚本/                  # 工位 1 产出区
├── 02_素材库/                      # 工位 2 产出区
└── 03_自动剪辑/                    # 工位 3 产出区
```

产出区默认被 `.gitignore` 忽略，避免把客户素材、成片、账号数据误提交到 GitHub。

## 合规与安全

本项目分享的是内容生产工作流与经验，**不构成法律意见，也不保证流量或审核结果**。TikTok Shop 的规则与当地法规会变，发布前请以官方最新政策为准；医疗宣称、儿童 / 新生儿相关表达、素材版权、肖像与隐私、AI 内容标注等都需要自行复核。详见 [docs/safety-and-compliance.md](docs/safety-and-compliance.md)。

**不要把任何 API Key、账号 Cookie、客户素材或真实未公开产品信息提交进仓库。**

## 来源

本仓库整理自作者提供的原版工作流文档（2026-12-26 导出，原文 revision 11）。开源化时做了结构重组、路径适配与模板补充，手册正文保留原意。脚本部分来自作者 2026-12-26 的 WorkBuddy 导出包（经筛选，仅收录 11 个核心脚本）。

## 贡献

欢迎 Issue / PR：扩充模板、补充脚本实现、翻译、修正合规词表和文档。请先读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

[MIT](LICENSE) © 2026 hh410980596 and contributors
