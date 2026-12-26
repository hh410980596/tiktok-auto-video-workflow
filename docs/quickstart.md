# 快速开始

> 对应[完整手册](workflow-playbook.md)的第 0、5 章。新电脑第一次开工，先做这里的第 0 步。
>
> 默认命令按越南语 / 儿童护肤示例编写；换市场、语种或品类先看 [market-adaptation.md](market-adaptation.md)。

## 第 0 步：先自检

在仓库根目录执行只读自检（不会安装或修改任何东西）：

```bash
python3 scripts/check_env.py --station all
```

Windows 用 `python`；macOS / Linux 用 `python3`。只看当前工位时，把 `--station all` 换成 `--station 1`、`2` 或 `3`。

手册第 5.1 节的原始一行版（等价，Windows / macOS 通用）：

```bash
python -c "import sys,shutil,os; print('py:',sys.version.split()[0]); print('ffmpeg:',shutil.which('ffmpeg')); print('ffprobe:',shutil.which('ffprobe')); [print(m,':',('OK' if __import__('importlib').util.find_spec(m) else 'MISSING')) for m in ['PIL','numpy','scenedetect','faster_whisper','whisper','edge_tts','pyJianYingDraft','pyCapCut']]; print('font_BeVietnamPro:', os.path.exists('shared_scripts/fonts/BeVietnamPro-Bold.ttf'))"
```

把结果报给用户确认，再按当前工位**只装自己需要的东西**。

## 第一步：系统底座 + 隔离虚拟环境

### macOS（zsh）

```bash
brew install ffmpeg
python3 -m venv .venv
source .venv/bin/activate
pip install pillow numpy
```

### Windows（PowerShell）

```powershell
winget install Gyan.FFmpeg
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install pillow numpy
```

## 第二步：按工位只装自己那几个包（禁止全装）

> 一次装齐 11 个核心脚本的依赖：`pip install -r requirements.txt`。下面的按工位命令仍适用于按需安装 / 工位 1 的切镜与拆解依赖。

### 工位 1 · 爆款拆解

```bash
pip install scenedetect[opencv] faster-whisper
```

### 工位 2 · 100GB+ 素材盘点

**无需装任何额外重包。** 只用第一步的 `ffmpeg` + `pillow` + `numpy` 即可；严禁给工位 2 装 Whisper 或 TTS。

### 工位 3 · 本地语言配音、草稿 / 自动混剪

```bash
pip install faster-whisper edge-tts
# 二选一或全装（按本机安装的剪辑软件）：
pip install pyjianyingdraft                                   # 国内剪映，仅限 5.9.x
pip install git+https://github.com/GuanYixuan/pyCapCut.git    # 国际版 CapCut
```

> **剪映红线**：国内剪映必须锁定 `5.9.x` 并关闭自动更新。`6.0+` 的 `draft_content.json` 已加密，脚本写入后会报「内容已损坏」。出海首选国际版 CapCut。

**字体**（字幕与封面用 `Be Vietnam Pro`，SIL Open Font License）：

```bash
python3 scripts/fetch_fonts.py
```

也可手动下载后放到 `shared_scripts/fonts/`：

- `https://raw.githubusercontent.com/google/fonts/main/ofl/bevietnampro/BeVietnamPro-Bold.ttf`
- `https://raw.githubusercontent.com/google/fonts/main/ofl/bevietnampro/BeVietnamPro-ExtraBold.ttf`

**国内网络慢**：`pip` 追加 `-i https://pypi.tuna.tsinghua.edu.cn/simple`；GitHub 字体直链超时，可让用户手动下载后放入 `shared_scripts/fonts/`。

## 第三步：三个工位分别新建会话

每次只让一个 Agent 干一个工位，防止上下文过载或秒数 / 脚本串台。分别新建对话，复制对应的启动词：

- **工位 1（只拆爆款 & 写 A/B 脚本）**：

  `请先读 docs/workflow-playbook.md（即《三工位自动出片工作流》），本次你只担任【工位 1】，严格遵守职责边界和交接协议，不要执行其他工位。`

- **工位 2（只盘 100GB+ 国内素材 & 出补拍清单）**：

  `请先读 docs/workflow-playbook.md（即《三工位自动出片工作流》），本次你只担任【工位 2】，严格遵守 100GB+ 防爆盘规则和 A/B/C 防穿帮分级，不要执行其他工位。`

- **工位 3（只做本地语言配音、A/B 混剪 & 质检）**：

  `请先读 docs/workflow-playbook.md（即《三工位自动出片工作流》），本次你只担任【工位 3】，严格基于工位 1 和工位 2 的交接文件开工，不要执行其他工位。`

## 第一轮接力顺序

1. **工位 1**：给产品卖点、是否具备 0+ 新生儿资质、1–3 条对标爆款。产出镜头需求表与 A/B 脚本后，先过**人工闸口 1**。
2. **工位 2**：给 `<RAW_MEDIA_ROOT>` 与 `<PROJECT_ROOT>`。先全盘建 `media_index.csv`，再让用户指定本批产品子目录；过**人工闸口 2**，交付精选清单 + 补拍清单。
3. **新开空白会话 → 工位 3**：先说自己本机装的是 CapCut 还是剪映 5.9.x、`<DRAFT_ROOT>` 路径，再读交接文件。过**人工闸口 3**，选择出口 A（剪映 / CapCut 草稿）或出口 B（本地无头渲染）。
4. 成片后跑 `qa_summary.py --safe_zone --check_anomalies` 与 `make_cover.py`，更新 `version_ledger.md`。
5. 复盘反馈要经用户确认后回写 `config/product_profiles/<产品名>.md` 或手册 / 脚本。

> 完整规则、合规红线与输出格式以[完整手册](workflow-playbook.md)为准。`shared_scripts/` 已收录 11 个核心脚本（现状与限制见 [scripts.md](scripts.md)）；缺的脚本按[脚本自举合约](script-contract.md)由当前工位现场生成。
