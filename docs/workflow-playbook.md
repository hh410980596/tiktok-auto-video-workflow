# TikTok 视频剪辑 · 三工位自动出片工作流（Agent 通用封装手册）

> **场景说明**：本手册原稿以 **TikTok Shop 越南站（儿童护肤）** 为完整示例。第 2–4 章里的越南语、南北越口音和儿童护肤合规词表是示例配置，不是流程限制。换市场 / 语种 / 品类请先看 [market-adaptation.md](market-adaptation.md)。

> **用途**：本文件是可随身携带、跨电脑、跨 Agent（Claude Code / Codex / Cursor / Gemini CLI / Antigravity，Windows / macOS 通用）的**唯一工作流规范**。  
> 把本文件放到**存有 100GB+ 原始素材的那台电脑**的项目根目录下，直接开 3 个互不干扰的 Agent 会话按工位接力执行——无需把 100GB 原片跨电脑上传。

> **开源仓库说明**：本页是仓库收录的手册正文。仓库导航见 [README](../README.md)，首次环境准备见 [quickstart.md](quickstart.md)。手册里的相对路径均按仓库根目录（即 `<PROJECT_ROOT>`）计算。 v0.3.0 已收录 11 个核心脚本，现状与限制见 [scripts.md](scripts.md)。

---

## 0. 顶部速用指南（一文给 3 个不同 Agent 用）

每次只让一个 Agent 干一个工位，防止上下文过载或秒数/脚本串台。分别新建对话，复制下面对应的一句话启动即可：

- **启动 Agent 1（只拆爆款 & 写 A/B 脚本）**：

  > `请先读 docs/workflow-playbook.md（即《三工位自动出片工作流》），本次你只担任【工位 1】，严格遵守职责边界和交接协议，不要执行其他工位。`
- **启动 Agent 2（只盘 100GB+ 素材 & 出补拍清单）**：

  > `请先读 docs/workflow-playbook.md（即《三工位自动出片工作流》），本次你只担任【工位 2】，严格遵守 100GB+ 防爆盘规则和 A/B/C 防穿帮分级，不要执行其他工位。`
- **启动 Agent 3（只做本地语言配音、A/B 混剪 & 质检）**：

  > `请先读 docs/workflow-playbook.md（即《三工位自动出片工作流》），本次你只担任【工位 3】，严格基于工位 1 和工位 2 的交接文件开工，不要执行其他工位。`

> **新电脑/白板机强制第 0 步**：无论担任哪个工位，如果这是首次在这台新电脑启动，**动手前必须先执行第 5.1 节自检命令**，列出缺少的系统工具、Python 包或脚本，**经用户确认后再按第 5.2–5.3 节按工位最小安装**（不要把工位 1/3 的重依赖装给工位 2）。

---

## 1. 公共规范与目录契约（适配 100GB+ 素材与跨平台）

### 1.1 100GB+ 素材防爆盘 4 条铁律（所有 Agent 必守）

1. **原始素材只读不动**：100GB+ 原片保留在外部只读路径 `<RAW_MEDIA_ROOT>`，**严禁整盘复制或移动进项目工作区**。
2. **禁止全盘抽图或全盘塞上下文**：严禁一次性对 100GB 全目录跑缩略图或把数百条文件的 `ffprobe` JSON 吐进对话。必须先用轻量 Python 脚本扫出**元数据索引表（`media_index.csv`）**，再按单品/子目录**分批抽总览图（每批 ≤ 50–80 条）**。
3. **只导出选中片段**：只有通过目视筛出的 A/B 档可用素材，才裁掉死段导出至 `<PROJECT_ROOT>/02_素材库/<批次>_精选/`。
4. **越界与危险操作先确认**：删原片、覆写交接文件、调用付费外部 API 之前，必须先向用户确认。

### 1.2 统一项目目录结构（`<PROJECT_ROOT>` 只放文本、索引、小体积精选片与成片）

```text
<PROJECT_ROOT>/
├── docs/workflow-playbook.md                   # 本手册（真源）
├── docs/quickstart.md                          # 环境自检与快速开始
├── templates/                                  # 交接文件模板
├── scripts/check_env.py                        # 只读环境自检
├── shared_scripts/                             # 公共 Python 脚本（优先复用已有库，缺失按附录自建）
│   └── fonts/                                  # Be Vietnam Pro 字体（不入库）
├── config/
│   └── product_profiles/                       # 分产品参数档（色彩/亮度/钩子/合规偏好，持续迭代）
│       └── <产品名>.md                          # 例：儿童氨基酸泡泡浴.md、儿童保湿面霜.md
├── 01_拆解与脚本/                               # 【工位 1 产出区】
│   ├── 爆款镜头需求表.md                        # 交接物 1（给工位 2 做缺口比对）
│   ├── ab_scripts.json                          # 交接物 2（给工位 3 做配音与分镜）
│   └── vn_slang_bank.md                         # 越南语口癖库
├── 02_素材库/                                   # 【工位 2 产出区】
│   ├── media_index.csv                          # 100GB+ 原片元数据总索引（0 Token 扫描结果）
│   ├── 补拍清单.md                              # 交接物 3（人工补拍指引）
│   └── <批次>_精选/                             # 仅含去死段、无中文穿帮的 60fps 精选片
│       ├── 素材清单.md                          # 交接物 4
│       └── durs.json                            # 交接物 5（每条精选素材精确秒数）
└── 03_自动剪辑/                                 # 【工位 3 产出区】
    └── <批次>/
        ├── _work_cut/                           # 音频、job_spec_*.json、--draft 草稿、qa/ 安全区拼图
        ├── 成片/                                # 最终 1080x1920 @60fps A/B 变体 MP4 + 封面
        └── version_ledger.md                    # 跨版本镜头复用率台账
```

### 1.3 全局安全与跨平台约定

- **API Key 安全**：所有付费语音/大模型 API Key 仅从环境变量或项目外 `.env`（如 `~/.config/app_api.env`）读取，**严禁硬编码进脚本或本目录文本**。
- **跨平台编码器**：Windows 有 NVIDIA GPU 时优先 `h264_nvenc`（失败自动回退 `libx264`）；macOS 直接走 `libx264`（`yuv420p`）。
- **脚本来源优先级**：若当前电脑已存在既定公共脚本库（`<SHARED_SCRIPTS_DIR>`），`shared_scripts/` 可直接指向或复用；若在新电脑独立运行且缺少脚本，由对应工位 Agent 按本文第 5.3 节规格现场生成轻量 Python 脚本（`python -m py_compile` 校验通过后再运行），不跨机拷大包。

### 1.4 本地自动剪辑 · 极致省 Token 6 条铁律

本地已有 100GB+ 素材库和本地算力，Token 只该花在「判断与写脚本」，绝不浪费在搬运重数据上：

1. **重计算 100% 留在本地 Python（0 Token）**：全盘索引（`media_index.csv`）、时长/帧率探测、死段/静帧扫描、10ms RMS 掐气口、Whisper 词级对齐、批量渲染、黑帧/静音检测全部在本地脚本跑完，**只把精简摘要结果汇报给 Agent**。
2. **本地素材库一次盘点、长期复用（0 重复看图）**：`<批次>_精选/素材清单.md` 和 `durs.json` 落盘后就是永久文本索引；后续同产品换新脚本或跑新 A/B 变体，**直接查文本清单选镜，严禁重复抽图、严禁重复读同一张图**。
3. **看图数量硬上限**：单次看总览图 ≤ 5–6 张、细查图 ≤ 2–3 张（一次 ≤ 5 条）；严禁逐文件调 `ffprobe` 或把几百行 CSV 全表打印进对话。
4. **工位切分 + 阶段清上下文**：工位 2 盘完素材、建完精选库后，**必须新开空白会话**进工位 3；工位 3 只读轻量的 `ab_scripts.json`、`素材清单.md`、`durs.json` 和当前产品配置档。
5. **草稿代理先排雷**：渲染前只跑 1 条 `render_viral.py --draft`（`360×640 @15fps`，约 2MB）一次改净入点/字幕/调色问题，禁止反复满血渲染和反复贴图。
6. **回复精炼**：只输出结论、文件路径和需要拍板的差异点，不输出长篇过程复述。

### 1.5 工作流 & Skill 持续迭代机制（分产品独立调优，越用越准）

不同产品对**色彩倾向、亮度、饱和度、高转化钩子动作、合规口径**要求完全不同，禁止用一套死参数硬套全品类：

1. **通用流程与产品参数彻底解耦**：

   - 每个单品在 `config/product_profiles/<产品名>.md` 独立建档，记录该品的：
   
     - **画面调色参数**：色彩倾向（如洗发泡泡偏清透冷亮 vs 润肤霜偏暖柔亲肤）、亮度/对比度/饱和度微调值（对应 `render_viral.py` 的预设或 `eq` 参数）；
     - **已验证钩子与镜序**：哪类前 3 秒动作完播最高、哪段文案卡点最顺；
     - **专属避坑与合规词**：该品特有的穿帮裁切区、白/黑名单弹窗图、禁止宣称点。
   - **严禁把单个产品的调色或偏好写死进通用主流程或共用脚本里。**
2. **每次交付后的强制「沉淀回写」闭环**：

   - 在剪辑、审片、投放复盘中，只要用户指出有效修改或反馈（例如“这款面霜底片偏黄要提亮降饱和”“这类钩子点击率翻倍”“这句越语本地人不用”），Agent **不能改完当前这条就忘**。
   - 每轮任务收尾时，必须主动提炼 2 类更新建议，**经用户确认后直接落盘**：
   
     1. **产品专属经验** → 写入 `config/product_profiles/<产品名>.md`（下次再剪该产品直接生效）；
     2. **跨产品通用改进** → 更新本手册对应条款或 `shared_scripts/` 脚本（并注明更新日期），让整个工作流/Skill 越跑越顺、同一个坑绝不踩第二次。

---

## 2. 【工位 1】爆款拆解 & A/B 合规脚本（越南语示例）

### 2.1 职责边界

- **只负责**：拆解越南站儿童护肤爆款视频（结构层 + 镜头层 + 文案层）→ 产出《爆款镜头需求表》与《越南语 A/B 复刻脚本》。
- **不负责**：不碰 100GB+ 国内素材，不做视频混剪渲染。

### 2.2 本工位工具链

1. **切镜与抽帧**：`PySceneDetect`（自动识别切镜时间轴）+ `extract_sheets.py` / `ffmpeg`（按 0.5–1 秒抽拼图看画面动作）。
2. **越南语逐字稿提取**：**Whisper（`language="vi"`，如 `faster-whisper` / `openai-whisper`）**。严禁使用只支持中文的 ASR（如 FunASR）。
3. **合规改写**：大模型对照下表红线输出地道越语口语 + 中文逐字回译。

### 2.3 合规红线（示例：TikTok Shop 越南站母婴；写脚本绝对禁碰）

1. **严禁儿科/皮肤病医疗词**：

   - 禁词：`trị rôm sảy`（治痱子）、`trị chàm sữa`（治湿疹/奶癣）、`trị hăm tã`（治红屁股）、`diệt khuẩn`（杀菌）、`kháng viêm`（抗炎）、`kháng nấm`（抗真菌）、`chữa`（治疗）、`đặc trị`（特效）。
   - 安全替换：`làm dịu da nhạy cảm`（舒缓敏感肌）、`dưỡng ẩm bảo vệ da`（保湿呵护肌肤）、`chăm sóc vùng da mặc tã`（呵护尿布区肌肤）、`làm sạch dịu nhẹ`（温和清洁）、`không cay mắt`（无泪不辣眼）。
2. **严禁极限与违规促销词**：

   - 禁词：`100% tự nhiên`、`an toàn tuyệt đối`、`tốt nhất`、`số 1`、`giá rẻ nhất`、`sale`、`giảm giá`、`freeship`。
3. **严禁跨年龄乱蹭「新生儿」词**：

   - 非 0+ 资质齐全的产品，**严禁出现 `trẻ sơ sinh`**（新生儿），统一使用 `cho bé`（给宝宝）或 `trẻ em`（儿童）。

### 2.4 中文脚本 → 本地语言脚本 · 4 道重构工序（越南语示例，严禁直译）

无论基于中文原稿改写还是参照爆款重构，**严禁拿中文句子逐字直译**，必须经过下面 4 道本土化重构：

1. **拆骨去皮（禁逐句硬翻）**：先剥掉中文脚本里的四字成语与夸张修辞（如“家人们闭眼冲”“嫩到掐出水”），只留下**纯事实提纲**（核心痛点 + 成分/质地事实 + 使用感受 + 行动引导），再**只看事实提纲用越南母语重新造句**。
2. **换人称与口癖 + 锁死南北越口音一致**：

   - 称呼用越南宝妈真实叫法 **`các mẹ ơi`、`mấy mom ơi`、`mẹ bỉm`**（禁直译 `Gia đình ơi`）；自称选 **`mình`** 或 **`em`**；句尾带自然口语助词（`luôn á`、`trời ơi`、`nha`/`nhé`）。
   - **锁死南北越一致性**：在 `ab_scripts.json` 明确写入 `"dialect": "north"`（北越河内：`nhé`、`thật sự`）或 `"dialect": "south"`（南越胡志明：`nha`、`thiệt sự`），整稿严禁混用。
3. **生活场景与气候痛点本土置换**：严禁照搬国内“秋冬换季起皮、暖气房干裂”；切入越南真实痛点——**全年湿热出汗、怕黏腻闷汗、长期待空调房干燥**（高频真实表达：`thấm nhanh, không bết dính`、`nằm điều hòa không khô da`、`mát dịu, thoáng da`）。
4. **语速卡秒 + 本地宝妈挑刺 + 口癖库沉淀**：

   - 越南语音节比中文长 **20%–35%，按目标秒数反推词数（3.5–4.5 个越南词/秒**）防止配音超长；
   - 拆越南真爆款时顺手把高频口癖沉淀进 `01_拆解与脚本/vn_slang_bank.md` 供写稿调用；
   - 初稿完成后跑一遍「越南本地宝妈挑刺自检」（删书面语、查直译语序、查南北越一致），输出「越南口语稿 + 意译中文 + 本土化改动说明」；首批校准范例存入 `style_examples.json`。

### 2.5 执行流程（4 步）

1. **拆解参考爆款**：对用户提供的 1–3 条越南站儿童护肤爆款视频，跑 Whisper(`vi`) 拿越南语逐字稿 + `PySceneDetect`/抽帧拿镜头时间轴，拆出：

   - **结构层**：前 3 秒钩子 / 痛点场景 / 产品演示 / 信任背书 / CTA（标明各段秒数）；
   - **镜头层**：每镜景别、机位、光线、物理动作（挤膏/搓泡/一抹化水/宝宝交互）、总镜数与平均镜长；
   - **文案层**：高共鸣口语表达与情绪转折点（同步沉淀进 `01_拆解与脚本/vn_slang_bank.md`）。
2. **抽象《爆款镜头需求表》**：将复刻所需的全部镜头编为 `S01, S02...`，标明每镜所需的**包装语言版本**（无字特写 / 英文 / 越文，绝对避开中文包装）。
3. **生成控变量 A/B 脚本**：按第 2.4 节「4 道本土化重构工序」重构文案（严格卡 3.5–4.5 词/秒），固定中段产品演示与信任背书（`body`），只拆 2 个变量位（3 × 2 = 6 条 A/B 变体）：

   - **3 版前 3 秒钩子**：`H1 痛点场景` / `H2 质地治愈微距特写` / `H3 宝妈反常识冲突`；
   - **2 版结尾 CTA**：`C1 紧迫福利引导` / `C2 信任背书 + 引导小黄车`。
   - 每段均必须包含：**地道越南口语（`vi_text`）+ 意译中文回译（`zh_back`）+ 建议时长 + 绑定镜头编号**，并附上本土化改动说明。
4. **【人工闸口 1】：先把拆解结论、中文回译、本土化改动说明与合规检查呈现给用户，用户确认后**再写入最终交接文件。

### 2.6 标准交接文件（写入 `<PROJECT_ROOT>/01_拆解与脚本/`）

1. **`爆款镜头需求表.md`**

   ```markdown
   | 需求编号 | 所属段落 | 画面与物理动作要求 | 景别/机位 | 建议秒数 | 包装语言要求 | 优先级 |
   |---|---|---|---|---|---|---|
   | S01 | 钩子 | 绵密泡泡/乳液微距挤出或涂抹特写 | 微距特写 | 1.5s | 无字/纯质地 | P0 |
   ```
2. **`ab_scripts.json`**

   ```json
   {
     "product": "儿童护肤单品名",
     "target_lang": "vi",
     "dialect": "north",
     "newborn_allowed": false,
     "hooks": [
       {"id": "H1", "angle": "痛点场景", "vi_text": "...", "zh_back": "...", "target_dur_sec": 3.0, "shot_ids": ["S01", "S02"]}
     ],
     "body": [
       {"id": "B1", "stage": "产品演示", "vi_text": "...", "zh_back": "...", "target_dur_sec": 12.0, "shot_ids": ["S03", "S04", "S05"]}
     ],
     "ctas": [
       {"id": "C1", "angle": "信任+小黄车", "vi_text": "...", "zh_back": "...", "target_dur_sec": 4.0, "shot_ids": ["S06"]}
     ]
   }
   ```
3. **`vn_slang_bank.md`**：持续记录越南本地高频口癖、开场白与本地人改稿范例。

### 2.7 工位 1 启动后动作

确认已读本工位规则，立刻向用户索要：**① 本批儿童护肤产品卖点（及是否含 0+ 新生儿资质）**、**② 1–3 条越南站对标爆款视频路径**。

---

## 3. 【工位 2】100GB+ 素材分批盘点、清洗 & 精准补拍清单

### 3.1 职责边界

- **只负责**：为 100GB+ 原片建立轻量索引 → 按单品/子目录分批看图 → 按“有无中文穿帮”A/B/C 分级 → 去死段导出 60fps 精选库 → 比对工位 1 需求产出《补拍清单》。
- **不负责**：不改写越南语脚本，不做最终成片剪辑。

### 3.2 本工位工具链

1. **全盘元数据索引脚本（`index_media.py`，0 Token）**：遍历 `<RAW_MEDIA_ROOT>`，调用 `ffprobe` 导出 `02_素材库/media_index.csv`（列：`rel_path, folder, size_mb, dur_sec, fps, width, height`）。
2. **分批抽图工具**：`make_sheets.py`（每批仅抽 ≤ 50–80 条，1 帧/条或长片 2 帧/条，5 列 15 帧/张）；重点长素材用 `fine_sheet.py`（一次 ≤ 5 条精查真动作秒数）。
3. **重命名与清洗工具**：`rename_batch.py` + `ffmpeg`（裁去死段导出精选片段，绝不修改 `<RAW_MEDIA_ROOT>` 原文件）。

### 3.3 出海素材清洗 4 条铁律

1. **A/B/C 防“中文穿帮”三级分档（最高优先级）**：

   - **A 档（0 中文，直接可用）**：挤膏/搓泡/一抹化水微距特写、宝宝皮肤涂抹/洗澡反应、纯无字空镜；
   - **B 档（边缘露中文，裁切可用）**：仅画面边角带少量中文，记录安全裁切参数（`crop_x / crop_y / zoom`）；
   - **C 档（中文瓶身/说明书正脸，严禁出海）：绝对不进精选库**，直接转为对应镜头的补拍缺口。
2. **主体清晰合焦铁律**：失焦、拉风箱、动态模糊、`<1s` 误触废片直接跳过。
3. **保丰富度原则**：同一场景的不同机位、不同角度的 A/B 档素材**全部保留**，严禁“多选一”删光，给工位 3 的 A/B 矩阵防判重留足库存。
4. **原盘只读原则**：所有导出片段统一写入 `<PROJECT_ROOT>/02_素材库/<批次>_精选/`。

### 3.4 100GB+ 素材 5 步安全流程

1. **Step 1 · 零消耗全盘建索引**：运行 `index_media.py` 扫描 `<RAW_MEDIA_ROOT>` 生成 `02_素材库/media_index.csv`，向用户汇报按子目录聚合的文件数与总大小，**让用户指定本批次先盘哪 1 个产品子目录**（每次只处理 1 批）。
2. **Step 2 · 分批抽总览图**：仅对选定批次（若超过 80 条自动分批）跑 `make_sheets.py`，AI 逐张看图过滤掉 C 档中文穿帮与模糊废片。
3. **Step 3 · 重点条细查与去死段导出**：对 A/B 档长素材跑 `fine_sheet.py` 定位真物理动作区间（砍掉前摇比划、拍地板、三脚架、发呆死段），保留原帧率（优先 60fps）无损导出到 `<批次>_精选/`，按 `{两位序号}_{A或B}_{≤8字动作}_{原主干}.MOV` 命名，并生成 `durs.json`。
4. **Step 4 · 1:1 缺口比对**：逐条核对 `<PROJECT_ROOT>/01_拆解与脚本/爆款镜头需求表.md`（若工位 1 尚未交稿，先输出全量可用 A/B 档清单待比对）。
5. **Step 5 · 【人工闸口 2】**：向用户交付《精选素材清单》和《精准补拍清单》（只列真正缺的新包装开盖/特写/特定动作镜头，不重复拍已有 A 档）。

### 3.5 标准交接文件（写入 `<PROJECT_ROOT>/02_素材库/`）

1. **`media_index.csv`**：100GB+ 全盘轻量元数据索引。
2. **`<批次>_精选/素材清单.md`**：

   ```markdown
   | 序号 | 文件名 | 帧率 | 时长(s) | 分级(A/B) | 裁切避穿帮建议 | 最佳真动作入点ss | 可匹配需求编号 |
   |---|---|---|---|---|---|---|---|
   ```
3. **`<批次>_精选/durs.json`**：`{"01_A_挤泡泡特写_IMG3210.MOV": 6.42, ...}`。
4. **`补拍清单.md`**：

   ```markdown
   | 缺口需求编号 | 必拍动作与画面 | 包装版本(英文/越文) | 景别与机位(建议中景+特写各1条) | 帧率要求 | 最短时长 | 避坑提示 |
   |---|---|---|---|---|---|---|
   ```

### 3.6 工位 2 启动后动作

确认已读本工位规则，立刻向用户索要：**① 100GB+ 原片的本机绝对路径 `<RAW_MEDIA_ROOT>`**、**② 当前 `<PROJECT_ROOT>` 路径**，以及是否先全盘跑一遍 `media_index.csv` 摸底。

---

## 4. 【工位 3】本地语言配音、A/B 自动混剪 & TikTok 安全区质检（越南语示例）

### 4.1 职责边界

- **只负责**：校验交接物 → 生成目标语言配音与词级强对齐字幕（示例：越南语）→ 排列组合生成 6 份 `job_spec` → 按需走 **双出口模式（出口 A：导出剪映/CapCut 可视化草稿**；**出口 B：`--draft` 审片后纯本地无头批量渲染**）+ TikTok 安全区质检与封面。
- **不负责**：不擅自篡改工位 1 已过审的本地语言脚本，绝不调用工位 2 未审核的 C 档中文穿帮原片。

### 4.2 本工位工具链与双出口模式（含越南语适配示例）

1. **越南语配音（`tts_vi.py`）**：

   - 测试冷启动期：默认 `edge-tts` 免费越南女声（如北越 `vi-VN-HoaiMyNeural`）；
   - 跑量替换期：支持切换 ElevenLabs API 或直接读取越南本地真人录音文件。
   - **口音锁定红线**：必须读取 `ab_scripts.json` 的 `"dialect"`（`north` / `south`），确保配音音色与脚本用词的南北越口径完全一致，严禁错配。
2. **掐气口 + 越南语强对齐（`tighten_audio.py --lang vi`）**：

   - 跳过仅支持中文的 FunASR，强制走 **Whisper（`language="vi"`）** 获取词级时间戳；
   - **越南语断行铁律**：必须按**空格词边界断行（每行 4–7 个越南词）**，严禁按固定字符数把越南语单词劈成两半。
3. **双出口渲染引擎（共用同一份 `job_spec_*.json`）**：

   - **出口 A · 剪映 / CapCut 可视化草稿导出（`export_jianying.py`，方便人工拖轨道精修，推荐冷启动与调色阶段使用）**：
   
     - **国际版 CapCut（推荐出海首选）**：使用 `pyCapCut`（`GuanYixuan/pyCapCut`），海外字效、音效与越南语字体兼容度高；
     - **国内剪映专业版 5.9.x**：使用 `pyJianYingDraft`（`GuanYixuan/pyJianYingDraft`）。**版本硬红线：国内剪映必须锁定在 `5.9.x` 并关闭自动更新！**（国内剪映 `6.0+` 已对 `draft_content.json` 加密，脚本写入后打开会报“内容已损坏”）。
     - 自动把 `job_spec.json` 里的镜头切片（`ss`/`dur`/`speed`/`crop`）、越语配音轨、逐句可编辑越南语字幕轨写入本地草稿箱 `<DRAFT_ROOT>`，打开软件即可直观微调色彩、亮度与卡点。
   - **出口 B · 纯本地无头批量直出（`render_viral.py` / `two_pass_render.py` / `batch_render.py`，模板跑稳后一次批产 6–20 条用）**：
   
     - 配合 `mix_sfx.py`、`version_ledger.py` 直接本地渲染 `1080×1920 @60fps` 成片；
     - **字体强制要求**：字幕与封面一律使用开源可商用 **`Be Vietnam Pro`（Bold / ExtraBold）** 或 `Noto Sans Bold`，保证越南语上下声调符号完整不发虚。
4. **质检与封面**：

   - `qa_summary.py --safe_zone --check_anomalies`：生成带 **TikTok 竖屏 UI 安全区框线**（避开右侧点赞/评论栏与底部文案区）的抽帧拼图及黑帧/静音检测；
   - `make_cover.py`：采用无字幕干净底帧（`*_clean_frame.jpg`）渲染越南语封面。

### 4.3 剪辑与 TikTok 合规铁律

1. **严禁手写裸 FFmpeg 拼接/字幕命令**：全部参数通过 `job_spec_<标签>.json` 交给渲染脚本统一处理比例、BT.709 色彩与 `yuv420p`。
2. **帧率死红线**：只允许对 **60fps 实拍素材**做慢放（`speed: 0.72~0.85`）；**24fps/30fps 素材严禁慢放（必须 `speed >= 1.0`）**。
3. **开场 0.5 秒黄金钩子 + 真物理变化入点**：首镜必须用高能微距特写或强情绪冲突；入点 `ss` 必须卡在挤膏/搓泡/涂抹真实发生的一瞬间。
4. **画面与声音纯净合规**：默认不配杂乱 BGM；严禁自制违规促销贴纸（Sale/Freeship/医疗词）；所有 B 档素材必须配置好裁切参数确保画面零中文穿帮。
5. **矩阵防判重**：6 条 A/B 变体除替换 `H1–H3` 和 `C1–C2` 外，通过 `version_ledger.py` 控制中段素材复用率，按需启用 `anti_dup` 与无文字镜头 `hflip`。

### 4.4 执行流程（5 步）

1. **交接检查 + 读产品配置档**：核对 `01_拆解与脚本/ab_scripts.json`、`02_素材库/<批次>_精选/durs.json`（及 `素材清单.md`）以及 `config/product_profiles/<产品名>.md`（若无则先用默认预设，本轮结束后新建），确认无缺口后锁定本批次目录。
2. **配音与越语字幕对齐**：先核对 `ab_scripts.json` 的 `"dialect"`（`north` / `south`）匹配对应南北越配音音色，再为 `H1/H2/H3 + body + C1/C2` 合成（或导入真人）越南语配音，掐气口并导出各段落精确秒数与词边界断行字幕。
3. **【人工闸口 3】排 6 份分镜 + 选择出口模式（A 可视化草稿 / B 无头渲染）**：

   - 自动生成 6 份 `job_spec_<H1-H3>_<C1-C2>.json`（每镜动作与越南语意 1:1 咬合，并应用该产品配置档的色彩/亮度预设）；
   - 向用户确认本批次走哪种出口：
   
     - **走出口 A（剪映 5.9 / CapCut 可视化草稿）**：直接跑 `export_jianying.py` 把 6 个草稿（或指定变体）写入用户草稿箱 `<DRAFT_ROOT>`，用户在软件里零等待直观调亮度、滤镜、微调字幕后导出；
     - **走出口 B（FFmpeg 本地直出）**：**先只对第 1 条跑 `--draft` 代理片**（`360×640 @15fps`，约 2MB），检查动作入点、调色亮度、越南语声调与断行、裁切是否露中文、UI 安全区，用户确认后再进下一步。
4. **批量交付与安全区质检**：

   - 出口 A 导出成片或出口 B 跑 `batch_render.py` 后，统一过 `qa_summary.py --safe_zone --check_anomalies` 抽查安全区拼图与黑帧/静音，配套 `make_cover.py` 生成越南语封面并更新 `version_ledger.md` 复用台账。
5. **复盘回写迭代（不可跳过）**：你在剪映/CapCut 里手调确定的亮度/对比度/色彩倾向、成片审片或投放反馈，在本轮收尾时必须由 Agent 提炼并经你确认，分别回写进 `config/product_profiles/<产品名>.md` 与本工作流/脚本中。

### 4.5 工位 3 启动后动作

先检查本机运行环境（`ffmpeg`、`Be Vietnam Pro` 字体、Whisper、`edge-tts`、`pyCapCut` / `pyJianYingDraft` 及 `shared_scripts/`），确认用户电脑装的是 **CapCut** 还是 **剪映 5.9.x** 及草稿箱路径 `<DRAFT_ROOT>`（软件「全局设置 → 草稿位置」可见），补齐缺项后再读交接文件开工。

---

## 5. 附录：白板新电脑自检、一键装机与脚本自举合约

### 5.1 第 0 步：白板电脑一键自检命令（先体检，确认后再装）

新 Agent 首次在陌生电脑开工时，先运行下面这段只读检查（Windows / macOS 通用），把检查结果报给用户确认：

```bash
python -c "import sys,shutil,os; print('py:',sys.version.split()[0]); print('ffmpeg:',shutil.which('ffmpeg')); print('ffprobe:',shutil.which('ffprobe')); [print(m,':',('OK' if __import__('importlib').util.find_spec(m) else 'MISSING')) for m in ['PIL','numpy','scenedetect','faster_whisper','whisper','edge_tts','pyJianYingDraft','pyCapCut']]; print('font_BeVietnamPro:', os.path.exists('shared_scripts/fonts/BeVietnamPro-Bold.ttf'))"
```

*(macOS 若系统命令为 `python3`，把开头的 `python` 改为 `python3`。)*

---

### 5.2 Win / Mac 分平台一键装机命令（隔离在 `.venv`，只装本工位所需）

**第一步：补齐系统底座并建独立虚拟环境（不污染全局 Python）**

- **Windows (PowerShell)**：

  ```powershell
  winget install Gyan.FFmpeg
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  pip install pillow numpy
  ```
- **macOS (zsh)**：

  ```bash
  brew install ffmpeg
  python3 -m venv .venv
  source .venv/bin/activate
  pip install pillow numpy
  ```

**第二步：按当前工位只装自己那几个包（禁止全装）**

- **【工位 1】爆款拆解**：

  ```bash
  pip install scenedetect[opencv] faster-whisper
  ```
- **【工位 2】100GB+ 素材盘点**：

  > **无需装任何额外重包！** 仅用第一步的 `ffmpeg` + `pillow` + `numpy` 即可（严禁给工位 2 装 Whisper 或 TTS）。
- **【工位 3】越语配音、剪映/CapCut 草稿 & 自动混剪**：

  ```bash
  pip install faster-whisper edge-tts
  # 二选一或全装（按本机安装的剪辑软件）：
  pip install pyjianyingdraft                                   # 国内剪映（仅限 5.9.x，务必关闭自动更新！）
  pip install git+https://github.com/GuanYixuan/pyCapCut.git    # 国际版 CapCut（越南出海首选）
  ```

  - `https://raw.githubusercontent.com/google/fonts/main/ofl/bevietnampro/BeVietnamPro-Bold.ttf`
  - `https://raw.githubusercontent.com/google/fonts/main/ofl/bevietnampro/BeVietnamPro-ExtraBold.ttf`

> **国内网络加速提示**：`pip` 慢时追加 `-i https://pypi.tuna.tsinghua.edu.cn/simple`；若 GitHub 字体直链超时，请用户手动下载 `BeVietnamPro-Bold.ttf` 和 `BeVietnamPro-ExtraBold.ttf` 放进 `<PROJECT_ROOT>/shared_scripts/fonts/`。

---

### 5.3 缺脚本时的最小自举合约（针对无预设脚本库的新电脑）

如果新电脑上 `<PROJECT_ROOT>/shared_scripts/` 为空（没有预先拷贝任何 `.py` 脚本），**当前工位 Agent 只需按下面约定的最小 CLI 接口现场生成本工位用到的脚本**，跑过 `python -m py_compile <script.py>` 后再对真实数据执行（不要生成其他工位的脚本）：

| 脚本名 | 所属工位 | 最小命令行入参约定 | 必须产出的输出与核心逻辑 |
|-|-|-|-|
| `index_media.py` | 工位 2 | `--src_dir <RAW_MEDIA_ROOT> --out <02_素材库/media_index.csv>` | 递归扫描 `.mp4/.mov`，调 `ffprobe` 提取 `rel_path, folder, size_mb, dur_sec, fps, width, height` 写入 CSV（**绝不加载图片、绝不打印全表到终端**） |
| `make_sheets.py` | 工位 2 | `--src_dir <某单品目录> --out_dir <_work_naming/sheets> [--limit 60] [--offset 0]` | 按批抽图（≤10s 取 1 帧，>10s 取 2 帧），5 列 15 帧/张拼成大图并打序号+文件名水印 |
| `fine_sheet.py` | 工位 2 | `--src_dir <目录> --out_dir <目录> --clips "a.MOV,b.MOV" --frames 6` | 对指定候选条等间隔抽 6 帧并打秒数水印，拼成细查图方便精准选入点 `ss` |
| `tts_vi.py` | 工位 3 | `--text "<越语>" --out <xx.mp3> [--voice vi-VN-HoaiMyNeural]` | 调用 `edge-tts` 生成越语配音（后续可扩展读取 `ELEVENLABS_API_KEY` 环境变量） |
| `tighten_audio.py` | 工位 1/3 | `--audio <xx.mp3/.wav> --out_dir <dir> --lang vi` | 10ms RMS 掐死气口导出 `audio_tight.wav`，再调 Whisper (`language="vi"`) 按**空格 4–7 词边界**断行输出 `audio_tight_meta.json`（含 `tight_dur` 与 `auto_subs`） |
| `export_jianying.py` | 工位 3 | `--spec <job_spec.json> --draft_root <草稿箱路径> --app <capcut\|jianying> [--draft_name <名称>]` | 读 `job_spec.json`，零重编码直接生成可编辑多轨草稿（视频切片 `ss/dur/speed` + 越语配音轨 + 可编辑越南语字幕轨）写入 `<DRAFT_ROOT>` |
| `render_viral.py` | 工位 3 | `--spec <job_spec.json> [--draft]` | 读 `job_spec.json`，按 `speed`（60fps 才准 `<1.0`）、`crop_x/y`、`Be Vietnam Pro` 字幕烧录与 `yuv420p` 导出；加 `--draft` 先出 `360x640 @15fps` 小文件审片 |
| `qa_summary.py` | 工位 3 | `--input_dir <成片> --sheet_dir <qa> --safe_zone --check_anomalies` | 抽帧画上 TikTok UI 安全区框线，并检测黑帧与长静音异常 |
| `make_cover.py` | 工位 3 | `--video <成片.mp4> --line1 ... --line2 ...` | 优先用无字幕干净底帧叠加 `Be Vietnam Pro` 越语封面字并同步归档 |