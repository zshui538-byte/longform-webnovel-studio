#!/usr/bin/env python3
"""
novel_state.py - 专属长篇网文项目初始化、状态核验与检查点快照工具

子命令：
  init             初始化新书目录与全部标准真值档案（不覆盖已有文件，除非 --force）
  check            核验目录结构、章序连续性、单章字数（3500-4000）、摘要同步与超期伏笔
  checkpoint       将当前全部真值档案打包为快照 JSON 存入 .memory/checkpoints/
  list-checkpoints 列出所有历史检查点快照
  rollback         从指定快照恢复真值档案（恢复前自动备份当前状态）
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

CJK_RE = re.compile(r"[\u4e00-\u9fff]")

CORE_FILES = [
    "00-世界主题大纲.md",
    "01-故事圣经.md",
    "02-角色与利益网络.md",
    "03-双层时间线与局中局.md",
    "04-伏笔与任务账本.md",
    "05-卷纲与细纲/总卷纲.md",
    "06-动态状态与章节摘要.md",
    "style/style-dna.md",
]


def cjk_len(text: str) -> int:
    return len(CJK_RE.findall(text))


def strip_md_meta(raw: str) -> str:
    text = raw.lstrip("\ufeff")
    if text.startswith("---"):
        parts = re.split(r"\r?\n---\r?\n", text, maxsplit=1)
        if len(parts) == 2:
            text = parts[1]
    lines = text.splitlines()
    idx = 0
    while idx < len(lines) and (not lines[idx].strip() or lines[idx].lstrip().startswith("#")):
        idx += 1
    return "\n".join(lines[idx:]).strip()


def templates(title: str, genre: str) -> dict[str, str]:
    today = datetime.now().strftime("%Y-%m-%d")
    return {
        "00-世界主题大纲.md": f"""# 《{title}》世界主题大纲（全书总纲）

- **建档日期**：{today}
- **核心题材**：{genre}
- **状态**：待完成 12 题世界主题大纲问答并经作者拍板

## 一、核心母题与一句话局势（防跑偏总锚）
- **一句话主线局势**：
- **终极走向与大结局构想**：

## 二、世界底层法则与绝对上限（严禁后期为爽感破限）
- **权力结构与社会生态**：
- **核心奇观 / 力量 / 规则体系与绝不打破的硬上限**：
- **全书稀缺资源与冲突源头**：

## 三、主角盘面、核心同行者与杠杆外挂
- **主角初始烂牌与底牌**：
- **伴侣 / 伙伴 / 队员分工规划**：
- **独特外挂 / 宠物 / 协作智能生命体**（能力杠杆、代价与隐藏因果）：

## 四、全书势力大棋盘
- **第一舞台 3–4 方核心角力势力与软肋**：
- **更高层幕后执棋者伏笔**：

## 五、全书多卷渐进蓝图（每卷 35–50 章）
- **第一卷**：
- **第二卷**：
- **第三卷**：
- **终局卷**：

## 六、第一卷任务链与局中局反转设计
- **明线渐进子任务（T1 → T2 → T3）**：
- **阶段大 BOSS / 终极死局**：
- **隐藏圈套真相与前文可回溯草蛇灰线**：
- **破局反制路径**：

## 七、本书专属风味与避雷备注
- **语域氛围 / 幽默边界 / 起名风格**：
- **本书额外专属雷点**：
""",
        "01-故事圣经.md": f"""# 《{title}》故事圣经

- **建档日期**：{today}
- **核心题材**：{genre}
- **单章基准**：3,500–4,000 中文汉字 ｜ 沉浸白描・质感剧情流 ｜ 零评述效果

## 一、核心脑洞与局势定位
- **一句话主线局势**：
- **夸张卖点与硬限制**（可以夸张，必须有脑子、有代价）：

## 二、力量 / 规则 / 筹码刻度
- **体系梯度与压制铁律**：
- **不可豁免的代价规则**：

## 三、核心势力与家族利益格局
| 势力 / 家族 / 派系 | 核心掌控资源 | 脆弱软肋 | 与其他势力的宿怨或暗中交易 |
| :--- | :--- | :--- | :--- |
| 势力甲 | | | |

## 四、本书硬禁忌（同步作者个人宪章 `author-preferences.md`）
1. 严禁评述效果（上帝点评、替读者下结论、路人解说吹捧、强行上价值）。
2. 严禁反派与配角无脑降智送人头、严禁配角沦为复读机，一切行动须符合自身或家族利益。
3. 严禁打破前期设定上限、严禁吃书/性格突变、严禁机械降神与强行洗白畜生反派。
4. 严禁主轴跑偏与详略倒置（60%+ 篇幅砸在核心博弈与关键转折；章名统一采用简短悬念词）。
5. 严禁 AI 高频撞名（林夜/叶辰/苏清雪/陆沉/沈栀等）。
""",
        "02-角色与利益网络.md": f"""# 《{title}》角色与利益网络

> 每位反复出场 2 次以上的重要角色，必须补全「利益绑定」「语言指纹」与「当前私下暗算」，严禁纸片工具人。
> 伴侣/队员与宠物/智能生命体/独特外挂按世界观与剧情需要启用，同样遵守独立人格、边界守恒与零评述铁律。

## 一、主角：[待填]
- **人格底色**：
- **利益绑定**：个人目标 ｜ 身后牵绊 ｜ 绝对底线
- **语言指纹**：说话节奏 ｜ 常用词偏好 ｜ 绝不会说的话
- **当前状态**：地点 ｜ 实力/身体 ｜ 手持关键筹码与物品
- **当前私下暗算**：
- **角色成长弧**：

---

## 二、核心同行者（伴侣 / 伙伴 / 队员，按需启用）
### [同行者名]（定位：伴侣 / 伙伴 / 专项队员）
- **人格底色与盲区**：性格主色 ｜ 底线 ｜ 易误判的盲区
- **不可替代的分工价值**：情报 / 实战 / 技术 / 门路 / 决策制衡
- **独立背景与私人诉求**：家族或旧组织牵绊 ｜ 可能与主角分歧的点
- **语言指纹**：说话节奏 ｜ 对主角称呼演变 ｜ 绝不会说的话
- **信任与羁绊进度**：当前阶段（利益捆绑/试探互助/托付后背）｜ 下次考验节点
- **当前状态**：地点 ｜ 身体/实力 ｜ 关键筹码

---

## 三、宠物 / 协作智能生命体 / 独特外挂（按世界观按需启用）
### [名称]（类型：灵宠 / 戒指老爷爷 / 秘境强者后代 / 都市类 AI 智能体）
- **来历与隐藏因果**：真实出身 ｜ 绑定缘由 ｜ 可能招致的旧敌或追查者
- **独立性格与交互风格**：脾气与说话特点（严禁沦为吹捧解说播报器）
- **核心能力与硬边界**：能做什么 ｜ **绝对不能做什么**
- **调用代价与暴露风险**：消耗（魂力/资源/算力痕迹/冷却/因果债）｜ 暴露后果
- **当前状态与自身执念**：苏醒度或权限等级 ｜ 帮主角背后自己的真实诉求

---

## 四、各方势力与博弈人物（按需复制）
### [角色名]（阵营 / 家族 / 职位）
- **人格底色**：
- **利益绑定**：个人诉求 ｜ 家族或派系利益 ｜ 不可触碰底线
- **语言指纹**：说话风格 ｜ 口癖或句式 ｜ 绝不会说的话
- **当前状态**：地点 ｜ 身体/实力 ｜ 关键筹码
- **当前私下暗算**：此刻背着主角或第三方正在谋划什么？
- **对主角的真实态度**：表面态度 vs 真实盘算
- **关键关系边**：
""",
        "03-双层时间线与局中局.md": f"""# 《{title}》双层时间线与局中局

> 严格区分「主角/读者已知」与「幕后作者真相」，防止角色未卜先知，同时为局中局反转提前埋下可回溯的客观草蛇灰线。

## 一、绝对时间轴（明线：主角与读者已知）
- Day 1（第1章）：[开局事件]

## 二、暗线棋局（作者真相：圈套与各方真实动作）
> 正文正式揭露前，严禁被未获知角色引用或暗示。
- **[局中局-A]** 执棋者： ｜ 表面任务： ｜ 真实圈套：
  - 已埋入的客观破绽/草蛇灰线：
  - 圈套合拢触发条件：

## 三、知情人信息边界表
| 核心秘密 / 真实意图 | 已知者（含章节） | 疑似察觉者 | 完全不知者（严禁越权） |
| :--- | :--- | :--- | :--- |
| 示例秘密 | | | |
""",
        "04-伏笔与任务账本.md": f"""# 《{title}》伏笔与渐进任务账本

## 一、当前阶段任务链（渐进蓄力 → 大 BOSS / 局中局反转）
- **当前卷与阶段大目标**：第一卷《待定》
- **前置子任务拼图**：
  - [T1] （目标 / 需周旋人物 / 代价与收获）｜ 状态：未开启
  - [T2] （目标 / 需周旋人物 / 代价与收获）｜ 状态：未开启
  - [T3] （目标 / 需周旋人物 / 代价与收获）｜ 状态：未开启
- **终局爆发 / 隐藏圈套开关**：完成 T1–T3 后触发的摊牌或反转 →

## 二、伏笔与利益债账本
> 状态仅限：`open` / `advance` / `resolved` / `deferred`；计划回收窗口请写明章节数字（如 `第10-15章` 或 `第12章`），便于脚本自动巡检超期伏笔。

| 编号 | 伏笔 / 利益债 / 延迟回旋镖 | 埋点章 | 计划回收窗口 | 重要度 | 状态 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| F001 | （待立项填写） | 第1章 | 第10-15章 | 主线 | open | |
""",
        "05-卷纲与细纲/总卷纲.md": f"""# 《{title}》总卷纲

## 第一卷：《待定》（预计第 1–40 章｜单卷 35–50 章完成一轮渐进任务与局中局反转）
- **卷核心矛盾**：
- **阶段渐进节奏**（遵循 4–5 章高压博弈 + 1 章复盘日常/冷线铺垫）：
  1. 铺垫入局与首个子任务（第 1–10 章）
  2. 多方周旋与利益借势（第 11–24 章）
  3. 任务收官与局中局反转爆发（第 25–33 章）
  4. 破局反制、打掉本卷 BOSS 与更大棋盘展开（第 34–40 章）
""",
        "06-动态状态与章节摘要.md": f"""# 《{title}》动态状态与章节摘要

## 当前进度卡
- **最新定稿章节**：第 0 章
- **累计正文汉字**：0
- **当前卷与阶段**：第一卷（立项中）
- **当前故事时间**：Day 0
- **主角当前位置与处境**：待开局
- **下一章承接承诺**：待确认第 1 章细纲
- **最近更新**：{today}

## 逐章精准摘要（每章 100–150 字，只记客观事实、筹码、关系与钩子）
""",
        "style/style-dna.md": f"""# 《{title}》文风 DNA 档案

- **更新日期**：{today}
- **默认基线**：沉浸白描・质感剧情流（可随时用 `extract_style.py` 投喂样章覆盖客观指标）

## 核心约束
- **单章字数**：3,500–4,000 中文汉字（2–3 个扎实博弈/推进场景）
- **零评述效果**：禁止上帝视角点评、替读者解读潜台词、路人解说吹捧、章末上价值
- **段落呼吸**：2–4 句自然段为主，段落长度变异系数 CV ≥ 0.22，拒绝连串电报体
- **标点克制**：中文弯引号 `“”`；旁白破折号全章 ≤ 2；全文感叹号 ≤ 10
- **千人千腔**：严格按 `02-角色与利益网络.md` 中各角色的语言指纹写对白
""",
    }


def cmd_init(args: argparse.Namespace) -> int:
    root = args.dir.resolve()
    (root / "05-卷纲与细纲").mkdir(parents=True, exist_ok=True)
    (root / "style").mkdir(parents=True, exist_ok=True)
    (root / "chapters").mkdir(parents=True, exist_ok=True)
    (root / ".memory" / "checkpoints").mkdir(parents=True, exist_ok=True)

    created, skipped = [], []
    for rel, content in templates(args.title, args.genre).items():
        path = root / rel
        if path.exists() and not args.force:
            skipped.append(rel)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        created.append(rel)

    print(f"[OK] 初始化完成：{root}")
    if created:
        print("  新建文件：" + "、".join(created))
    if skipped:
        print("  已存在跳过：" + "、".join(skipped))
    return 0


def parse_chapter_num(filename: str) -> int | None:
    m = re.search(r"第0*(\d+)章|ch[-_]?0*(\d+)", filename, re.IGNORECASE)
    if not m:
        return None
    return int(m.group(1) or m.group(2))


def cmd_check(args: argparse.Namespace) -> int:
    root = args.dir.resolve()
    if not root.is_dir():
        print(f"[ERROR] 书目录不存在：{root}", file=sys.stderr)
        return 2

    warnings: list[str] = []
    errors: list[str] = []

    # 1. 核心文件存在性
    for rel in CORE_FILES:
        if not (root / rel).is_file():
            errors.append(f"缺少核心真值文件：{rel}")

    # 2. 章节扫描与连续性、字数核验
    chap_dir = root / "chapters"
    chapters: list[tuple[int, Path, int]] = []
    if chap_dir.is_dir():
        for p in sorted(chap_dir.glob("*.md")):
            num = parse_chapter_num(p.name)
            if num is None:
                warnings.append(f"章节文件命名不规范（无法识别章号）：{p.name}")
                continue
            words = cjk_len(strip_md_meta(p.read_text(encoding="utf-8")))
            chapters.append((num, p, words))
    chapters.sort(key=lambda x: x[0])

    latest_ch = chapters[-1][0] if chapters else 0
    total_words = sum(w for _, _, w in chapters)

    nums = [n for n, _, _ in chapters]
    if nums:
        expected = list(range(1, latest_ch + 1))
        missing = sorted(set(expected) - set(nums))
        if missing:
            errors.append(f"章节编号断档，缺失第 {missing} 章")
        dups = sorted({n for n in nums if nums.count(n) > 1})
        if dups:
            errors.append(f"章节编号重复：第 {dups} 章")

    for n, p, w in chapters:
        if w < args.min_words or w > args.max_words:
            warnings.append(f"第 {n} 章（{p.name}）字数 {w} 不在目标区间 {args.min_words}–{args.max_words}")

    # 3. 检查动态状态同步
    state_file = root / "06-动态状态与章节摘要.md"
    if state_file.is_file() and latest_ch > 0:
        st = state_file.read_text(encoding="utf-8")
        m_prog = re.search(r"最新定稿章节\*\*[:：]\s*第\s*(\d+)\s*章", st)
        if not m_prog:
            warnings.append("06-动态状态与章节摘要.md 中未解析到「最新定稿章节」字段")
        else:
            recorded = int(m_prog.group(1))
            if recorded != latest_ch:
                errors.append(f"动态状态未同步：进度卡记录第 {recorded} 章，但 chapters/ 实际最新为第 {latest_ch} 章")
        for n, _, _ in chapters:
            if not re.search(rf"第\s*0*{n}\s*章", st):
                warnings.append(f"06-动态状态与章节摘要.md 疑似缺少第 {n} 章摘要")

    # 4. 检查超期或临期伏笔
    hook_file = root / "04-伏笔与任务账本.md"
    overdue_hooks: list[str] = []
    due_soon_hooks: list[str] = []
    if hook_file.is_file() and latest_ch > 0:
        for line in hook_file.read_text(encoding="utf-8").splitlines():
            if not line.strip().startswith("|"):
                continue
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cols) < 6 or not re.match(r"^F\d+", cols[0]):
                continue
            fid, desc, _planted, window, _imp, status = cols[:6]
            if status.lower() not in ("open", "advance"):
                continue
            win_nums = [int(x) for x in re.findall(r"\d+", window)]
            if not win_nums:
                continue
            upper = max(win_nums)
            lower = min(win_nums)
            if latest_ch > upper:
                overdue_hooks.append(f"{fid}（{desc[:24]}，窗口 {window}，已超 {latest_ch - upper} 章）")
            elif lower <= latest_ch + 2:
                due_soon_hooks.append(f"{fid}（{desc[:24]}，窗口 {window}）")

    print(f"=== 项目一致性核验：{root.name} ===")
    print(f"正式章节：{len(chapters)} 章（最新第 {latest_ch} 章）｜累计正文汉字：{total_words}")
    if overdue_hooks:
        print("\n[超期未收伏笔提醒]")
        for h in overdue_hooks:
            print(f"  - {h}")
    if due_soon_hooks:
        print("\n[临期活跃伏笔]")
        for h in due_soon_hooks:
            print(f"  - {h}")
    if errors:
        print("\n[ERROR 必须修复]")
        for e in errors:
            print(f"  - {e}")
    if warnings:
        print("\n[WARNING 建议关注]")
        for w in warnings:
            print(f"  - {w}")
    if not errors and not warnings and not overdue_hooks:
        print("[PASS] 档案结构、章序、状态同步与伏笔账本全部一致。")

    return 1 if errors else 0


def snapshot_files(root: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    for rel in CORE_FILES:
        p = root / rel
        if p.is_file():
            data[rel] = p.read_text(encoding="utf-8")
    outline_dir = root / "05-卷纲与细纲"
    if outline_dir.is_dir():
        for p in sorted(outline_dir.glob("*.md")):
            rel = str(p.relative_to(root)).replace("\\", "/")
            data[rel] = p.read_text(encoding="utf-8")
    return data


def cmd_checkpoint(args: argparse.Namespace) -> int:
    root = args.dir.resolve()
    cp_dir = root / ".memory" / "checkpoints"
    cp_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_label = re.sub(r"[^0-9A-Za-z_\-\u4e00-\u9fff]+", "_", args.label).strip("_") or "manual"
    out_file = cp_dir / f"{ts}_{safe_label}.json"
    payload = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "label": args.label,
        "files": snapshot_files(root),
    }
    out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] 已创建检查点快照：{out_file}（含 {len(payload['files'])} 个档案文件）")
    return 0


def cmd_list_checkpoints(args: argparse.Namespace) -> int:
    cp_dir = args.dir.resolve() / ".memory" / "checkpoints"
    if not cp_dir.is_dir():
        print("暂无检查点快照。")
        return 0
    snaps = sorted(cp_dir.glob("*.json"))
    if not snaps:
        print("暂无检查点快照。")
        return 0
    for p in snaps:
        print(f"  - {p.name}")
    return 0


def cmd_rollback(args: argparse.Namespace) -> int:
    root = args.dir.resolve()
    cp_dir = root / ".memory" / "checkpoints"
    target = Path(args.file)
    if not target.is_file():
        target = cp_dir / args.file
    if not target.is_file():
        print(f"[ERROR] 找不到快照文件：{args.file}", file=sys.stderr)
        return 2

    # 恢复前先自动留一份安全备份
    backup_ns = argparse.Namespace(dir=root, label="pre_rollback_auto")
    cmd_checkpoint(backup_ns)

    payload = json.loads(target.read_text(encoding="utf-8"))
    files: dict[str, str] = payload.get("files", {})
    for rel, content in files.items():
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
    print(f"[OK] 已从 {target.name} 恢复 {len(files)} 个真值档案（正文章节未受影响）。")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="长篇网文真值档案初始化、核验与检查点工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="初始化新书目录与模板")
    p_init.add_argument("--dir", type=Path, required=True)
    p_init.add_argument("--title", required=True)
    p_init.add_argument("--genre", default="玄幻/都市/悬疑")
    p_init.add_argument("--force", action="store_true", help="覆盖已存在的模板文件")
    p_init.set_defaults(func=cmd_init)

    p_chk = sub.add_parser("check", help="核验书稿结构、章序、状态与伏笔")
    p_chk.add_argument("--dir", type=Path, required=True)
    p_chk.add_argument("--min-words", type=int, default=3500)
    p_chk.add_argument("--max-words", type=int, default=4000)
    p_chk.set_defaults(func=cmd_check)

    p_cp = sub.add_parser("checkpoint", help="创建真值档案检查点快照")
    p_cp.add_argument("--dir", type=Path, required=True)
    p_cp.add_argument("--label", default="milestone")
    p_cp.set_defaults(func=cmd_checkpoint)

    p_ls = sub.add_parser("list-checkpoints", help="列出历史检查点")
    p_ls.add_argument("--dir", type=Path, required=True)
    p_ls.set_defaults(func=cmd_list_checkpoints)

    p_rb = sub.add_parser("rollback", help="从检查点回滚真值档案")
    p_rb.add_argument("--dir", type=Path, required=True)
    p_rb.add_argument("--file", required=True, help="快照文件名或完整路径")
    p_rb.set_defaults(func=cmd_rollback)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
