# 换市场 / 换语种 / 换品类

本仓库的三工位方法面向 TikTok 短视频生产；**完整落地示例是 TikTok Shop 越南站 · 儿童护肤**。  
手册、模板、脚本默认值里仍保留了这个示例的越南语与母婴合规内容——它们是**示例配置**，不是框架限制。换到别的市场、语种或品类时，请把下面这些模块一起换掉。

## 可以直接复用的骨架

- 三个工位的职责边界与独立会话接力
- 目录契约与交接文件（镜头需求、A/B 脚本、素材清单、补拍清单、product profile、version ledger）
- 100GB+ 素材防爆盘：只读原片 → 全盘元数据索引 → 分批总览图 → 精选库
- 草稿先行、人工闸口、小样审片后再批量渲染
- A/B 变体结构：3 个钩子 × 2 个 CTA
- 安全区抽帧质检、黑帧 / 静音检测、复盘回写机制
- `shared_scripts/` 中的索引 / 抽图 / 裁剪 / 渲染 / 质检等脚本实现

> 当前的 `render_viral.py` 会按 9:16 居中裁切并烧录字幕；如果要改画幅、平台或字幕风格，也要一起重写这些参数。脚本的已知缺口见 [scripts.md](scripts.md)。

## 换场景时必须替换

| 要换的模块 | 当前示例（越南站 · 儿童护肤） | 换成你的目标场景 |
|---|---|---|
| 目标市场 / 平台规则 | TikTok Shop 越南站、越南当地法规 | 目标站点的最新官方规则 + 当地法律；不要照搬词表 |
| 手册 [2.3](workflow-playbook.md) 合规红线 | 越南语母婴医疗 / 极限 / 新生儿词表 | 按目标市场与品类重新建立合规词表，验证成分 / 功效 / 年龄资质 |
| 手册 [2.4](workflow-playbook.md) 语言重构 | 越南语 4 道重构、南北越口音、4–7 词 / 行 | 目标语言的本土母语改写；重新确定口语、方言与断行规则 |
| 配音与 ASR | `tts_vi.py` 默认 `vi-VN-HoaiMyNeural`；`tighten_audio.py --lang vi` | 选目标语言的 TTS 音色；改 `--lang`、`--voice`、Whisper 模型与断行逻辑 |
| 字幕字体 | Be Vietnam Pro | 换支持目标语言变音符号的字体，检查实际渲染 |
| `ab_scripts.json` | `target_lang: "vi"`、`dialect: "north"`、`newborn_allowed: false` | 改 `target_lang`、`dialect`；新生儿 / 年龄表达只在有资质时用 |
| 产品档案 | `templates/product_profile.template.md` 中的儿童护肤字段 | 换成目标品类的资质、成分、调色与钩子，存放在 `config/product_profiles/<产品名>.md` |
| 口癖库 | `templates/vn_slang_bank.template.md` / `vn_slang_bank.md` | 建立目标语言的 slang bank（可以沿用同样的表结构） |
| 样例文案 | `templates/ab_scripts.example.json` 里的儿童护肤单品 | 换成你的产品与目标语言的真实卖点（示例文本要保持占位） |

## 换场景检查清单

- [ ] 我确认目标市场、平台（TikTok Shop / 其他）、语种与品类的合规要求
- [ ] 我重新读了目标站点的官方规则，没有照搬越南母婴词表
- [ ] `ab_scripts.json` 的 `target_lang` / `dialect` 与配音、字幕一致
- [ ] TTS 音色与当地口音匹配，我听母语者复核过
- [ ] 字幕字体能正确渲染目标语言的变音符号 / 上下标
- [ ] 字幕断行规则不是按中文或越南语的字符数硬切的
- [ ] `config/product_profiles/<产品名>.md` 已按新品类重新建
- [ ] 第 2–4 章里的「越南语 / 儿童护肤」文字我已按目标场景替换
- [ ] 重新验证 `render_viral.py` / `export_jianying.py` 的画幅、帧率、裁切与字体
- [ ] 发布前按目标市场规则重做安全区与文案审核

## 保持通用，不要照搬的部分

手册中的这些说法是越南站示例：`Whisper(language="vi")`、`vn_slang_bank.md`、`Be Vietnam Pro` 字体、`vi-VN-HoaiMyNeural` 音色，以及 2.3 节的越南语禁用词表。  
换场景时把它们当成「可复制的模块模板」，不要当成「通用规则」。
