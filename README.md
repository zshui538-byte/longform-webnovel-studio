# Longform Webnovel Studio

面向**强逻辑、群像博弈、渐进式爆发与局中局反转**的中文长篇网络小说创作 Agent Skill（原生适配 Google Antigravity / Claude Code / Codex 等支持 `SKILL.md` 的 Agent 环境）。

## 核心特性

* **阶段零前置引擎（世界主题大纲问答）**：开书前强制通过 5 大模块 12 题标准问答锁定世界观底层、硬上限、冲突源头、多卷蓝图与第一卷局中局，先定 `00-世界主题大纲.md` 再向下派生全套档案。
* **百万字级三层记忆防失忆**：
  * 七大纯文本 Markdown 真值档案（世界母纲、故事圣经、角色与利益网络、双层时间线与局中局、伏笔与任务账本、卷纲与细纲、动态状态与章节摘要）。
  * 严格区分「作者真相」与「读者/角色已知」，维护知情人信息边界，杜绝角色未卜先知。
  * 写前强制按需组装 **Recall Brief** 切片，写后强制回写状态并支持本地快照回滚。
* **群像利益网 + 同行者与世界观外挂体系**：
  * 全员具备独立人格、语言指纹、家族/派系利益绑定与私下暗算，拒绝纸片工具人与复读机配角。
  * 按世界观按需引入伴侣/伙伴/队员及宠物/协作智能生命体/独特外挂（戒指老爷爷、秘境强者后代、都市类 AI 全能智能体等），严守 70% 主角自身周旋的杠杆边界与代价规则。
* **沉浸白描・质感剧情流 & 零评述腔去 AI 味**：
  * 单章默认 **3,500–4,000 中文汉字**，85% 主角有限视角 + ≤15% 局部暗线视角，65% 智斗博弈 + 35% 硬核交锋。
  * 配套零依赖 Python 工程脚本，分级拦截大纲元词漏入、上帝评述腔、低幼系统播报、高频 AI 句式、集体震惊模板、破折号/感叹号咆哮、电报体碎句及段落长度匀称度异常（CV 统计学检测）。
* **双模式连载 + 样章文风提取 + 旧稿逆向导入**：
  * 默认单章控盘确认细纲，支持一键切换区间批量连写（每章独立质检与回写）；
  * 内置样章文风 DNA 客观指标提取脚本与旧稿逆向反推导入规程。

## 目录结构

```text
longform-webnovel-studio/
├── SKILL.md                           # 总控入口、创作铁律、渐进式文档路由与写作闭环
├── references/
│   ├── author-preferences.md          # 作者个人专属创作规则与 8 大绝对雷点（最高优先级）
│   ├── world-theme-interview.md       # 阶段零：5 大模块 12 题世界主题大纲问答规程
│   ├── memory-architecture.md         # 七大真值档案规范 + 写前 Recall 切片 + 写后回写协议
│   ├── de-ai-craft.md                 # 沉浸白描・零评述腔三层去 AI 味手册与正反改写对照
│   ├── genre-playbooks.md             # 玄幻仙侠 / 都市脑洞 / 悬疑无限流专项逻辑护栏
│   ├── workflow-modes.md              # 阶段零至阶段四（开书/单章/批量/旧稿导入）操作规程
│   └── style-dna-guide.md             # 样章文风 DNA 提取与按书微调指南
└── scripts/
    ├── check_chapter.py               # 分级去 AI 味、零评述、统计学节奏自动质检脚本
    ├── extract_style.py               # 样章客观节奏与标点统计提取脚本
    └── novel_state.py                 # 新书脚手架初始化、一致性核验与检查点快照回滚
```

## 快速安装

将本仓库克隆到你的全局技能目录即可生效（无需任何第三方 Python 包，需 Python 3.10+）：

```bash
# Antigravity 全局技能目录
git clone https://github.com/zshui538-byte/longform-webnovel-studio.git ~/.gemini/config/skills/longform-webnovel-studio
```

## 常用脚本命令

```bash
# 1. 初始化一本新书的标准真值目录
python scripts/novel_state.py init --dir "./我的新书" --title "我的新书" --genre "玄幻权谋"

# 2. 对单章正文执行分级去 AI 味、零评述与统计学质检（默认 3500-4000 汉字）
python scripts/check_chapter.py --chapter "./我的新书/chapters/第001章_章名.md"

# 3. 从 1-3 篇参考样章提取客观文风 DNA
python scripts/extract_style.py --input sample1.md --out "./我的新书/style/style-dna.md"

# 4. 核验项目章序、字数、动态状态同步与超期伏笔
python scripts/novel_state.py check --dir "./我的新书"

# 5. 创建/回滚真值档案检查点快照
python scripts/novel_state.py checkpoint --dir "./我的新书" --label "vol1_mid"
```

## 自定义扩展

直接编辑 `references/author-preferences.md` 即可随时增删个人雷点、感情线占比、视角切换策略与节奏偏好，保存后所有后续章节自动生效。

## License

MIT
