#!/usr/bin/env python3
"""
check_chapter.py - 专属长篇网文分级去 AI 味、零评述与统计学质感质检脚本

特性：
- 默认基准字数：3500 - 4000 中文汉字（可通过 --min-words / --max-words 覆盖）
- 三级判定：
  - BLOCKING：硬伤（元叙事/大纲术语漏入、装饰符号、异常省略号、半截断章、引号严重失配），命中则 exit 1
  - WARNING：评述效果/上帝总结、AI 高频句式、集体震惊模板、破折号/叹号过密、AI 套词聚集、
             模糊套话密度、转折词重复、段落均匀 CV<0.18、电报体连串碎句、连续同开头、字数越界
  - INFO：节奏体检与超长句换气提醒

用法：
  python check_chapter.py --chapter path/to/第001章.md
  python check_chapter.py --chapter path/to/第001章.md --min-words 3500 --max-words 4000 --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from statistics import mean, median, stdev

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

CJK_RE = re.compile(r"[\u4e00-\u9fff]")

# ---------- BLOCKING 规则（硬伤，必须清零） ----------
META_LEAK_RE = re.compile(
    r"(核心动机|信息边界|信息落差|锚定效应|沉没成本|利益最大化|认知共鸣|"
    r"情绪外化|性格过滤|行为约束|此处埋伏笔|埋下伏笔|读者(?:可能|会|应该|也许)|"
    r"接下来(?:就是|将会|即将)|(?:故事|剧情)发展到了|我们(?:不妨|来看))"
)
DECOR_SYMBOL_RE = re.compile(r"[✦✨◆●▪★◇❖➤▸▹►■□▲△▼▽]")
BAD_ELLIPSIS_RE = re.compile(r"(?:\.{3,}|。{3,})")

# ---------- WARNING 规则（去 AI 味与零评述） ----------
COMMENTARY_PATTERNS = [
    (re.compile(r"这一刻.{0,12}(?:分水岭|标志着|改变了|注定|成为)"), "上帝视角意义拔高"),
    (re.compile(r"(?:没人|没有人|谁也|谁都)不知道.{0,18}(?:将|会|已经|正在)"), "上帝视角剧透预告"),
    (re.compile(r"不得不说.{0,16}(?:高明|老辣|厉害|聪明|狠辣|周密)"), "旁白评述人物手段"),
    (re.compile(r"言下之意(?:便是|就是|再明显不过)"), "旁白强行解读潜台词"),
    (re.compile(r"(?:真正的较量|风暴|暗流|好戏).{0,8}(?:才刚刚开始|刚刚拉开帷幕|悄然转动)"), "预告片式收尾"),
    (re.compile(r"命运的齿轮.{0,10}(?:开始|悄然|缓缓)"), "AI 模板宿命评述"),
    (re.compile(r"(?:从某种意义上(?:说|来看)|值得注意的是|毋庸置疑|不言而喻|不难看出|显而易见|众所周知)"), "报告/说教评述腔"),
    (re.compile(r"这(?:正是|便是).{1,14}的(?:高明|可怕|厉害|精明)之处"), "旁白解说布局高明"),
    (re.compile(r"(?:弱肉强食的世界|这就是现实|人生就是如此|权力结构|情绪机制|重新校准)"), "强行上价值或分析术语"),
    (re.compile(r"(?:叮[，,！!\s]*(?:恭喜宿主|检测到宿主)|宿主(?:太厉害|太强了|真聪明|这一手))"), "低幼系统/AI捧哏播报腔"),
]

AI_SHELL_RE = re.compile(r"(?:不是[^。！？\n]{1,28}而是|并非[^。！？\n]{1,28}而是|与其说[^。！？\n]{1,28}不如说)")
CROWD_SHOCK_RE = re.compile(
    r"(?:全场|众人|所有人|在场(?:的人|众人)?)[，,]?(?:都|全|齐齐|纷纷|顿时|瞬间)?(?:震惊|惊呆|倒吸.{0,3}凉气|目瞪口呆|哗然|惊呼|死寂|鸦雀无声)"
)
DRAMATIC_CLICHE_WORDS = [
    "死寂", "轰然", "骤然", "猛地", "猛然", "瞳孔骤缩",
    "倒吸一口凉气", "眼底闪过一丝", "缓缓吐出一口浊气", "嘴角勾起一抹",
]
HEDGE_WORDS = ["似乎", "仿佛", "宛如", "犹如", "可能", "或许", "大概", "隐约", "某种程度上"]
TRANSITION_WORDS = ["然而", "不过", "与此同时", "另一方面", "尽管如此", "话虽如此"]

DIALOGUE_RE = re.compile(r"(“[^”\n]*”|「[^」\n]*」)")


def strip_metadata(raw: str) -> str:
    """剥离 YAML frontmatter 和开头章标题行。"""
    text = raw.lstrip("\ufeff")
    if text.startswith("---"):
        parts = re.split(r"\r?\n---\r?\n", text, maxsplit=1)
        if len(parts) == 2:
            text = parts[1]
    lines = text.splitlines()
    # 跳过开头空行与一级/二级 Markdown 标题行（如 # 第001章 xxx）
    idx = 0
    while idx < len(lines) and (not lines[idx].strip() or lines[idx].lstrip().startswith("#")):
        idx += 1
    return "\n".join(lines[idx:]).strip()


def cjk_len(text: str) -> int:
    return len(CJK_RE.findall(text))


def split_paragraphs(text: str) -> list[str]:
    paras = [p.strip() for p in re.split(r"\r?\n+", text) if p.strip()]
    return [p for p in paras if not p.startswith("#") and p != "---"]


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"([。！？…]+)", text)
    sents: list[str] = []
    buf = ""
    for part in parts:
        if re.fullmatch(r"[。！？…]+", part):
            buf += part
            if buf.strip():
                sents.append(buf.strip())
            buf = ""
        else:
            buf += part
    if buf.strip():
        sents.append(buf.strip())
    return [s for s in sents if cjk_len(s) > 0]


def strip_dialogues(text: str) -> str:
    return DIALOGUE_RE.sub("", text)


def line_matches(lines: list[str], regex: re.Pattern[str]) -> list[tuple[int, str]]:
    hits: list[tuple[int, str]] = []
    for i, line in enumerate(lines, start=1):
        for m in regex.finditer(line):
            hits.append((i, m.group(0)))
    return hits


def run_check(chapter_path: Path, min_words: int, max_words: int) -> dict:
    raw = chapter_path.read_text(encoding="utf-8")
    body = strip_metadata(raw)
    lines = body.splitlines()
    paragraphs = split_paragraphs(body)
    narration = strip_dialogues(body)
    total_cjk = cjk_len(body)

    issues: list[dict] = []

    def add(severity: str, rule: str, location: str, detail: str, suggestion: str) -> None:
        issues.append(
            {
                "severity": severity,
                "rule": rule,
                "location": location,
                "detail": detail,
                "suggestion": suggestion,
            }
        )

    # ===== 1. BLOCKING 检查 =====
    for ln, snippet in line_matches(lines, META_LEAK_RE):
        add(
            "BLOCKING",
            "meta-term-leak",
            f"正文第 {ln} 行",
            f"大纲/分析元词或元叙事漏入正文：「{snippet}」",
            "删除元叙事与分析术语，改写为角色现场行动、对白或具体事实。",
        )

    for ln, snippet in line_matches(lines, DECOR_SYMBOL_RE):
        add(
            "BLOCKING",
            "decorative-symbol",
            f"正文第 {ln} 行",
            f"正文混入装饰符号：「{snippet}」",
            "删除所有装饰符号，场景分隔请使用纯空行。",
        )

    for ln, snippet in line_matches(lines, BAD_ELLIPSIS_RE):
        add(
            "BLOCKING",
            "bad-ellipsis",
            f"正文第 {ln} 行",
            f"非规范省略号：「{snippet}」",
            "统一替换为中文六点省略号「……」。",
        )

    if paragraphs:
        last_char = paragraphs[-1].rstrip()[-1]
        if last_char not in "。！？…”’」』》】）":
            add(
                "BLOCKING",
                "truncated-ending",
                f"末段（第 {len(paragraphs)} 段）",
                f"章节末尾疑似半截断章，末字符为「{last_char}」",
                "补全结尾句与合法中文终止标点，确保章末钩子完整落定。",
            )

    left_q = body.count("“")
    right_q = body.count("”")
    if abs(left_q - right_q) >= 2:
        add(
            "BLOCKING",
            "unbalanced-quotes",
            "全章",
            f"中文双引号数量失配：“={left_q}， ”={right_q}",
            "核对全章对话引号，补齐遗漏的开合引号。",
        )

    # ===== 2. WARNING 检查 =====
    # 2.1 字数门槛
    if total_cjk < min_words:
        add(
            "WARNING",
            "wordcount-low",
            "全章",
            f"正文汉字数 {total_cjk}，低于目标下限 {min_words}",
            "检查是否缺少应有的博弈回合或细节铺垫，补充实质推进场景（切忌注水或加评述）。",
        )
    elif total_cjk > max_words:
        add(
            "WARNING",
            "wordcount-high",
            "全章",
            f"正文汉字数 {total_cjk}，高于目标上限 {max_words}",
            "检查是否存在冗余解释或可拆至下一章的尾巴，适度收紧节奏。",
        )

    # 2.2 评述效果 / 上帝总结
    for regex, label in COMMENTARY_PATTERNS:
        for ln, snippet in line_matches(lines, regex):
            add(
                "WARNING",
                "commentary-voice",
                f"正文第 {ln} 行",
                f"命中评述效果（{label}）：「{snippet}」",
                "删除上帝解说或意义拔高，改用人物具体微反应、动作、对白潜台词或筹码结果呈现。",
            )

    # 2.3 高频 AI 对比句式
    shell_hits = line_matches(lines, AI_SHELL_RE)
    if len(shell_hits) >= 2:
        preview = "；".join(f"L{ln}:{s}" for ln, s in shell_hits[:4])
        add(
            "WARNING",
            "ai-contrast-shell",
            f"全章（共 {len(shell_hits)} 处）",
            f"高频 AI 对比壳（不是…而是… / 并非…而是…）：{preview}",
            "改写为直接陈述或具象对比，全章尽量不超过 1 次。",
        )

    # 2.4 全场集体震惊模板
    for ln, snippet in line_matches(lines, CROWD_SHOCK_RE):
        add(
            "WARNING",
            "crowd-shock-cliche",
            f"正文第 {ln} 行",
            f"命中集体震惊模板：「{snippet}」",
            "改为写 1–2 个不同利益立场人物的分化动作或沉默反应。",
        )

    # 2.5 旁白破折号密度
    narration_dashes = narration.count("——")
    if narration_dashes >= 3:
        add(
            "WARNING",
            "em-dash-overuse",
            "全章旁白",
            f"旁白破折号「——」出现 {narration_dashes} 次（建议 ≤ 2 次）",
            "将多余破折号改回逗号、句号、冒号或自然动作衔接。",
        )

    # 2.6 咆哮感叹号控量
    total_excl = body.count("！") + body.count("!")
    narr_excl = narration.count("！") + narration.count("!")
    if total_excl > 10 or narr_excl > 4:
        add(
            "WARNING",
            "exclamation-overuse",
            "全章",
            f"感叹号偏密：全文 {total_excl} 次（上限 10），旁白 {narr_excl} 次（上限 4）",
            "降低标点咆哮感，旁白尽量用句号保持白描冷峻质感。",
        )

    # 2.7 AI 戏剧套词/套动作聚集
    cliche_counts = {w: body.count(w) for w in DRAMATIC_CLICHE_WORDS if body.count(w) > 0}
    cliche_total = sum(cliche_counts.values())
    if cliche_total >= 4:
        detail = "、".join(f"{w}×{c}" for w, c in cliche_counts.items())
        add(
            "WARNING",
            "dramatic-cliche-cluster",
            "全章",
            f"AI 戏剧套词/套动作聚集共 {cliche_total} 次：{detail}",
            "删改套动作，换成本场景独有的具体动作或器物反应。",
        )

    # 2.8 模糊套话密度
    if total_cjk > 0:
        hedge_counts = {w: body.count(w) for w in HEDGE_WORDS if body.count(w) > 0}
        hedge_total = sum(hedge_counts.values())
        hedge_density = hedge_total / (total_cjk / 1000.0)
        if hedge_density > 2.5:
            detail = "、".join(f"{w}×{c}" for w, c in hedge_counts.items())
            add(
                "WARNING",
                "hedge-density-high",
                "全章",
                f"模糊套话密度 {hedge_density:.2f} 次/千字（阈值 > 2.5）：{detail}",
                "能确定观察到的画面直接白描，去掉多余的「似乎/仿佛/或许」。",
            )

    # 2.9 同一转折词重复
    trans_counts = {w: body.count(w) for w in TRANSITION_WORDS if body.count(w) >= 3}
    if trans_counts:
        detail = "、".join(f"{w}×{c}" for w, c in trans_counts.items())
        add(
            "WARNING",
            "transition-word-repeat",
            "全章",
            f"公式化转折词重复 ≥ 3 次：{detail}",
            "通过事件推进、动作打断或视角切换实现自然转折，减少显性转折词。",
        )

    # 2.10 段落长度变异系数（CV）
    para_lens = [cjk_len(p) for p in paragraphs if cjk_len(p) > 0]
    cv = 0.0
    if len(para_lens) >= 5:
        avg_p = mean(para_lens)
        if avg_p > 0:
            cv = stdev(para_lens) / avg_p
            if cv < 0.18:
                add(
                    "WARNING",
                    "paragraph-uniformity",
                    f"全章 {len(para_lens)} 段",
                    f"段落长度变异系数 CV={cv:.3f}（阈值 < 0.18），段落过分均匀呈机器排版感",
                    "打破匀称感：铺垫周旋用 60–140 字饱满段，转折/落点用 10–30 字短段错落。",
                )

    # 2.11 电报体连串短碎句段（非纯对话）
    max_tele_run = 0
    curr_tele_run = 0
    tele_end_idx = 0
    for idx, p in enumerate(paragraphs, start=1):
        is_pure_dialog = bool(re.fullmatch(r"[“「].*[”」]", p.strip()))
        p_sents = split_sentences(p)
        if (not is_pure_dialog) and cjk_len(p) <= 25 and len(p_sents) <= 1:
            curr_tele_run += 1
            if curr_tele_run > max_tele_run:
                max_tele_run = curr_tele_run
                tele_end_idx = idx
        else:
            curr_tele_run = 0
    if max_tele_run >= 4:
        add(
            "WARNING",
            "telegram-short-paragraphs",
            f"第 {tele_end_idx - max_tele_run + 1}–{tele_end_idx} 段附近",
            f"连续 {max_tele_run} 段为非对话单句短碎段（电报体）",
            "合并同一动作链或场景的碎段为 2–4 句自然段落，仅保留真正承压的转折短段。",
        )

    # 2.12 连续同开头句子（列表感：仅在段内或未跨对话的连续叙述句中检测，防跨段对话误杀）
    narr_sents = split_sentences(narration)
    max_same_prefix = 1
    same_sample = ""
    for p in paragraphs:
        p_narr = strip_dialogues(p).strip()
        if not p_narr:
            continue
        p_sents = split_sentences(p_narr)
        curr_same = 1
        for i in range(1, len(p_sents)):
            p1 = re.sub(r"[^\u4e00-\u9fff]", "", p_sents[i - 1])[:2]
            p2 = re.sub(r"[^\u4e00-\u9fff]", "", p_sents[i])[:2]
            if len(p1) == 2 and p1 == p2:
                curr_same += 1
                if curr_same > max_same_prefix:
                    max_same_prefix = curr_same
                    same_sample = p2
            else:
                curr_same = 1
    if max_same_prefix >= 3:
        add(
            "WARNING",
            "list-like-openers",
            "单段连续叙述",
            f"检测到同段内连续 {max_same_prefix} 句以「{same_sample}」开头，呈列表式 AI 结构",
            "变换句首主语、动作切入或环境带入，打破排比清单感。",
        )

    # ===== 3. INFO 节奏体检 =====
    dialog_chunks = DIALOGUE_RE.findall(body)
    dialog_cjk = sum(cjk_len(d) for d in dialog_chunks)
    dialog_ratio = (dialog_cjk / total_cjk) if total_cjk > 0 else 0.0
    short_dialog_ratio = (
        sum(1 for d in dialog_chunks if cjk_len(d) <= 15) / len(dialog_chunks)
        if dialog_chunks
        else 0.0
    )
    narr_sent_lens = [cjk_len(s) for s in narr_sents]
    med_sent = median(narr_sent_lens) if narr_sent_lens else 0.0

    long_sents = [s for s in narr_sents if cjk_len(s) > 80]
    if long_sents:
        add(
            "INFO",
            "long-sentence-breath",
            f"全章（共 {len(long_sents)} 句）",
            f"存在 {len(long_sents)} 句超过 80 汉字的叙述长句，示例：「{long_sents[0][:30]}…」",
            "核查是否读起来断气；如非刻意长镜头，适度拆句换气。",
        )

    blocking_count = sum(1 for x in issues if x["severity"] == "BLOCKING")
    warning_count = sum(1 for x in issues if x["severity"] == "WARNING")
    info_count = sum(1 for x in issues if x["severity"] == "INFO")

    return {
        "chapter": chapter_path.name,
        "passed_blocking": blocking_count == 0,
        "clean_pass": blocking_count == 0 and warning_count == 0,
        "metrics": {
            "cjk_words": total_cjk,
            "target_range": [min_words, max_words],
            "paragraphs": len(para_lens),
            "avg_para_words": round(mean(para_lens), 1) if para_lens else 0.0,
            "para_cv": round(cv, 3),
            "median_narration_sentence_words": round(med_sent, 1),
            "dialogue_ratio": round(dialog_ratio, 3),
            "short_dialogue_ratio": round(short_dialog_ratio, 3),
            "narration_em_dashes": narration_dashes,
            "total_exclamations": total_excl,
        },
        "summary": {
            "blocking": blocking_count,
            "warning": warning_count,
            "info": info_count,
        },
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="长篇网文章节分级去 AI 味与质感质检脚本")
    parser.add_argument("--chapter", type=Path, required=True, help="章节 Markdown/TXT 文件路径")
    parser.add_argument("--min-words", type=int, default=3500, help="最低汉字数（默认 3500）")
    parser.add_argument("--max-words", type=int, default=4000, help="最高汉字数（默认 4000）")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出")
    args = parser.parse_args()

    if not args.chapter.is_file():
        print(f"[ERROR] 文件不存在：{args.chapter}", file=sys.stderr)
        return 2

    res = run_check(args.chapter, args.min_words, args.max_words)

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        m = res["metrics"]
        s = res["summary"]
        status = "PASS" if res["clean_pass"] else ("WARN" if res["passed_blocking"] else "BLOCKED")
        print(f"=== 章节质检报告 [{status}]：{res['chapter']} ===")
        print(
            f"字数：{m['cjk_words']}（目标 {args.min_words}–{args.max_words}）｜"
            f"段落：{m['paragraphs']}（均 {m['avg_para_words']} 字，CV={m['para_cv']}）｜"
            f"叙述句中位：{m['median_narration_sentence_words']} 字"
        )
        print(
            f"对白占比：{m['dialogue_ratio']*100:.1f}%（≤15字短对白 {m['short_dialogue_ratio']*100:.1f}%）｜"
            f"旁白破折号：{m['narration_em_dashes']}｜全文叹号：{m['total_exclamations']}"
        )
        print(f"汇总：BLOCKING={s['blocking']} ｜ WARNING={s['warning']} ｜ INFO={s['info']}")
        for idx, item in enumerate(res["issues"], start=1):
            print(f"\n  {idx}. [{item['severity']}] {item['rule']} @ {item['location']}")
            print(f"     现象：{item['detail']}")
            print(f"     建议：{item['suggestion']}")

    return 0 if res["passed_blocking"] else 1


if __name__ == "__main__":
    sys.exit(main())
