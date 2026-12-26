# TikTok Video Editing · Three-Station AI Video Workflow

[简体中文](README.md) | English

An agent-agnostic, file-based workflow for turning TikTok reference videos and a 100GB+ local footage library into localized short videos.

> **Scope**: the three-station skeleton, footage triage, draft review and safe-zone QA apply to TikTok short-video production in general. The complete worked example in this repository is **TikTok Shop Vietnam · children's skincare**. For another market / language / category, use the [market adaptation checklist](docs/market-adaptation.md).

> **v0.3.0 status**: this repository contains the playbook, templates, and **11 core Python scripts** in `shared_scripts/` (see [docs/scripts.md](docs/scripts.md), written in Chinese). It is still not turnkey software, and the bundled scripts have documented gaps. Missing scripts can be generated from the [script contract](docs/script-contract.md).

## How it works

Three isolated agent sessions (Claude Code, Codex, Cursor, Gemini CLI, Antigravity, etc.) hand off files instead of passing raw media or huge JSON through a context window:

| Station | What it does | Key outputs |
|---|---|---|
| 1 · Research & script | Break down 1–3 reference videos; localize scripts to the target language (Vietnamese example); design 3 hooks × 2 CTAs | shot requirements, `ab_scripts.json`, slang bank |
| 2 · Footage triage | Index 100GB+ of read-only source footage; batch contact sheets; grade Chinese-label spoilers A/B/C; cut 60fps selects | `media_index.csv`, selects, `durs.json`, reshoot list |
| 3 · Voice & edit | Local-language TTS / alignment (Vietnamese example), six `job_spec` variants, CapCut / Jianying draft export or headless FFmpeg render, safe-zone QA, cover | final cuts, QA sheets, covers, version ledger |

## Design highlights

- **100GB+ safe workflow** — source footage stays read-only; index metadata first, review in batches of at most 50–80 clips, export only selected ranges.
- **Localization, with a Vietnamese worked example** — Whisper (`vi`), a four-pass rewrite process, locked north/south dialect, line breaks at Vietnamese word boundaries.
- **Compliance built in** — medical / superlative / newborn claim red lines, A/B/C grading for visible Chinese labels, TikTok UI safe-zone QA.
- **Draft before render** — review a 360×640@15fps draft first, then render 1080×1920@60fps; never slow down 24/30fps footage.
- **Two export paths** — editable CapCut / Jianying 5.9.x drafts, or fully local headless batch rendering.
- **Learns per product** — a separate product profile per SKU; confirmed feedback is written back for the next run.

## Quick start

1. Clone this repository onto the computer that holds the source footage; use the repository root as `<PROJECT_ROOT>`.
2. Read [docs/workflow-playbook.md](docs/workflow-playbook.md) (Chinese) and [docs/quickstart.md](docs/quickstart.md).
3. Start one fresh agent session per station. From the playbook:

   - Station 1: `请先读 docs/workflow-playbook.md，本次你只担任【工位 1】，严格遵守职责边界和交接协议，不要执行其他工位。`
   - Station 2: `请先读 docs/workflow-playbook.md，本次你只担任【工位 2】，严格遵守 100GB+ 防爆盘规则和 A/B/C 防穿帮分级，不要执行其他工位。`
   - Station 3: `请先读 docs/workflow-playbook.md，本次你只担任【工位 3】，严格基于工位 1 和工位 2 的交接文件开工，不要执行其他工位。`
4. On a new machine, run `python3 scripts/check_env.py --station all` first, then install only what the current station needs.

## Repository map

- [docs/workflow-playbook.md](docs/workflow-playbook.md) — complete source-of-truth playbook
- [docs/quickstart.md](docs/quickstart.md) — environment check, install commands, startup prompts
- [docs/script-contract.md](docs/script-contract.md) — minimal CLI contract for shared scripts
- [docs/scripts.md](docs/scripts.md) — bundled scripts, verification status and known limitations
- [requirements.txt](requirements.txt) — Python dependencies for the bundled scripts
- [docs/market-adaptation.md](docs/market-adaptation.md) — what to replace when moving to another market, language or category
- [docs/safety-and-compliance.md](docs/safety-and-compliance.md) — scope, copyright, privacy and compliance notes
- [templates/](templates/) — handoff templates and examples
- [scripts/check_env.py](scripts/check_env.py) — read-only environment checker

## Safety and scope

This is not legal advice and does not guarantee reach or review outcomes. TikTok Shop policies and local rules change; verify current official requirements and your own rights to use every asset. Never commit API keys, cookies, customer footage or private product information.

## Source and license

Adapted from the author's original workflow document, exported 2026-12-26 (revision 11). Released under the [MIT License](LICENSE).
