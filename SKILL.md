---
name: longform-webnovel-studio
description: >-
  专属长篇中文网络小说全流程创作与连载控盘技能（3500-4000字大章、沉浸白描质感剧情流、强逻辑群像博弈与局中局反转、深度去AI味与零评述腔）。
  适用于：开新长篇小说、规划世界观/势力利益网/卷纲与细纲、按三层记忆续写长篇连载（支持单章控盘与批量连写）、导入旧稿反推设定与时间线、提取样章文风DNA、对已有章节执行分级去AI味精修与逻辑一致性审查。
---

# 专属长篇网文工坊（Longform Webnovel Studio）

面向**高逻辑、强群像博弈、渐进爆发与局中局反转**的长篇中文网络小说创作系统。通过本地 Markdown 真值档案维持百万字级上下文不崩盘，通过「三层去 AI 味 + Python 统计学与硬规则脚本」确保成稿质感克制、零评述腔、有呼吸感。

## 一、不可妥协的创作铁律（每章必守）

1. **单章基准字数：3,500 – 4,000 中文汉字**（不含标题与元数据；单章须包含 2–3 个推进场景或博弈回合，绝不靠注水或内心独白凑字）。
2. **零评述效果（绝对禁令）**：严禁旁白上帝视角点评、替读者下结论、事后解说“这一手多么高明/这一刻改变了命运”，严禁借路人嘴当解说员。局势变化、算计成败与情绪冲击，一律只通过**行动、对白潜台词、筹码变化与人物微反应**呈现，把顿悟的快感留给读者。
3. **有脑子、有逻辑、拒无脑爽**：设定、力量、脑洞与冲突可以大胆夸张，但因果链必须闭环、代价必须守恒。反派与配角智商全程在线，绝不为了抬高主角而集体降智送人头。
4. **渐进式蓄力爆发 + 局中局反转**：大阶段按「拆解子任务/收集筹码 → 清理外围障碍 → 摊牌决战」渐进推高；常设明暗双线，主角看似圆满收官的事可能是幕后执棋者布下的圈套，反转必须有前置草蛇灰线支撑，严禁临时吃书。
5. **全员独立人格与利益网（含同行者与协作体）**：每个重要角色都有独立性格、语言指纹、家族/派系利益绑定与自己的小算盘。主角身边的**伴侣/伙伴/队员**与**宠物/协作智能生命体/独特外挂**（如戒指老爷爷、秘境强者后代、都市类 AI 全能智能体）均按世界观与剧情需要引入，同样具备独立人格、能力边界、使用代价与隐藏因果，绝不沦为纯工具人、无脑捧哏或免费解说播报器。
6. **沉浸白描・质感剧情流**：默认 2–4 句自然段落，长短句与长短段交错；单句成段仅用于重击、揭秘、切镜或章末钩子，禁止连串电报体碎句，禁止破折号与感叹号咆哮，禁止“全场倒吸凉气”式模板。
7. **先读真值切片再动笔，写完必检必回写**：严禁凭记忆裸写；每章落盘后必须跑 `scripts/check_chapter.py` 质检并通过（无 `BLOCKING` 硬伤、处理 `WARNING`），随后更新动态状态与伏笔账本。

## 二、触发路由与渐进式文档加载

> **全局必读**：无论进入哪种模式，都必须优先遵循 [author-preferences.md](./references/author-preferences.md)（作者个人专属创作规则与 8 大绝对雷点）。其余参考文档按需加载，不要一次全塞进上下文：

| 用户意图 | 执行模式 | 必读参考文档 | 对应脚本 |
| :--- | :--- | :--- | :--- |
| 开新书 / 构思新故事 / 确定世界主题大纲 | **阶段零：世界主题问答 → 开书建档** | [author-preferences.md](./references/author-preferences.md)<br>[world-theme-interview.md](./references/world-theme-interview.md)<br>[workflow-modes.md](./references/workflow-modes.md)（阶段零与阶段一）<br>[genre-playbooks.md](./references/genre-playbooks.md)（仅读对应题材节）<br>[memory-architecture.md](./references/memory-architecture.md) | `scripts/novel_state.py init` |
| 写下一章 / 续写第 N 章（默认） | **单章控盘** | [author-preferences.md](./references/author-preferences.md)<br>[workflow-modes.md](./references/workflow-modes.md)（阶段二）<br>[memory-architecture.md](./references/memory-architecture.md)（切片协议）<br>[de-ai-craft.md](./references/de-ai-craft.md) | `scripts/check_chapter.py`<br>`scripts/novel_state.py check` |
| 连写第 X–Y 章 / 批量推进 N 章 | **批量推进** | [author-preferences.md](./references/author-preferences.md)<br>[workflow-modes.md](./references/workflow-modes.md)（阶段三）<br>[de-ai-craft.md](./references/de-ai-craft.md) | 每章跑 `check_chapter.py` + 末轮 `novel_state.py check` |
| 导入已有旧稿 / 接着旧小说写 | **旧稿逆向导入** | [author-preferences.md](./references/author-preferences.md)<br>[workflow-modes.md](./references/workflow-modes.md)（阶段四）<br>[memory-architecture.md](./references/memory-architecture.md) | `scripts/novel_state.py init` |
| 投喂样章模仿文风 / 调教本书语感 | **文风 DNA 提取** | [style-dna-guide.md](./references/style-dna-guide.md) | `scripts/extract_style.py` |
| 精修去 AI 味 / 审稿 / 查逻辑漏洞 | **三层审修** | [author-preferences.md](./references/author-preferences.md)<br>[de-ai-craft.md](./references/de-ai-craft.md)<br>[genre-playbooks.md](./references/genre-playbooks.md) | `scripts/check_chapter.py` |

## 三、标准工作区目录（一本小说 = 一个独立书目录）

初始化新书时运行：

```powershell
python C:\Users\Administrator\.gemini\config\skills\longform-webnovel-studio\scripts\novel_state.py init --dir "<书目录>" --title "<书名>" --genre "<题材>"
```

生成的标准真值结构：

```text
<书名>/
├── 00-世界主题大纲.md          # ★ 启动前置问答定稿：世界母纲、终极命题、大卷蓝图与第一卷局中局
├── 01-故事圣经.md              # 由母纲派生的执行圣经：硬上限刻度、代价规则、势力软肋与硬禁忌
├── 02-角色与利益网络.md         # 主角、伴侣/伙伴/队员、宠物/智能体/独特外挂、各方势力人物画像与暗算
├── 03-双层时间线与局中局.md     # 绝对时间锚点、明线任务 vs 暗线圈套、知情人信息边界
├── 04-伏笔与任务账本.md         # 渐进爆发任务链（子任务→BOSS/反转）+ 伏笔编号账本（F001…）
├── 05-卷纲与细纲/
│   ├── 总卷纲.md               # 全书大卷推进、明暗线交汇与核心成长弧
│   └── 细纲_第001章.md         # 单章细纲 或 细纲_第001-005章.md 区间细纲
├── 06-动态状态与章节摘要.md     # 当前唯一进度源、近章钩子、逐章精确摘要、下章承接承诺
├── style/
│   └── style-dna.md            # 本书文风 DNA（可由 extract_style.py 从样章提取并微调）
├── chapters/                   # 正式定稿：第001章_章名.md
└── .memory/
    └── checkpoints/            # 状态检查点快照，支持一键回滚
```

## 四、每章写作标准闭环（绝对顺序）

1. **读切片（Recall Brief）**：按 [memory-architecture.md](./references/memory-architecture.md) 仅组装本章所需上下文（本章细纲 + 前 2 章末衔接段 + 近 5–10 章摘要 + 出场角色档案与暗算 + 到期/临期伏笔 + 信息边界与世界硬规则 + `style/style-dna.md`）。若发现信息越权、逻辑断层或角色动机不足，先向作者指出并补桥，不硬写。
2. **确认细纲门禁**：
   - **单章控盘模式**：未获用户确认本章细纲，绝不直接落正文。
   - **批量推进模式**：先一次性向用户确认区间细纲（如第 X–Y 章每章冲突、暗线推进与钩子），确认后连续逐章走完第 3–5 步，中途不打断，全部完成后集中提交审阅报告。
3. **落盘成稿**：严格按 3,500–4,000 字、沉浸白描质感与零评述铁律一次成稿，写入 `chapters/第NNN章_章名.md`。
4. **确定性脚本质检 + 三层去味精修**：
   ```powershell
   python C:\Users\Administrator\.gemini\config\skills\longform-webnovel-studio\scripts\check_chapter.py --chapter "<书目录>/chapters/第NNN章_章名.md" --min-words 3500 --max-words 4000
   ```
   - 凡出现 `BLOCKING`（截断、大纲元词、装饰符号、错误标点）**必须立即修复并复跑脚本直到归零**。
   - 凡出现 `WARNING`（评述腔、AI 高频句式、段落匀称 CV 过低、破折号/感叹号超标、电报体、集体震惊）逐处回到语境精修（确因角色台词或特殊情境需保留的，须在交付说明中写明理由）。
   - 对照 [de-ai-craft.md](./references/de-ai-craft.md) 与 [author-preferences.md](./references/author-preferences.md) 做一次 30 秒语境复读：删净评述句、确认角色台词贴合语言指纹、无复读机配角、无打破前期上限、无详略倒置、无主轴跑偏、无角色越权知情。
5. **强制回写记忆与一致性核验**：
   - 更新 `06-动态状态与章节摘要.md`（进度、本章 100–150 字客观摘要、下章承接承诺）。
   - 更新 `02-角色与利益网络.md`（出场角色的最新位置/伤势/持有物/利益得失/关系变化与新暗算）。
   - 更新 `03-双层时间线与局中局.md`（推进绝对时间锚点、新增或变更知情人名单、暗线圈套进度）。
   - 更新 `04-伏笔与任务账本.md`（标记已推进/已回收伏笔与子任务状态，登记新埋草蛇灰线）。
   - 跑状态核验脚本（并可在关键节点打检查点快照）：
     ```powershell
     python C:\Users\Administrator\.gemini\config\skills\longform-webnovel-studio\scripts\novel_state.py check --dir "<书目录>"
     ```
