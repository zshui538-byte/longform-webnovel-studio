#!/usr/bin/env python3
"""
extract_style.py - 样章文风 DNA 客观指标提取脚本

从 1 个或多个参考样章中提取客观节奏与标点统计指标（纯统计学，不抄袭原文内容），
生成可直接写入 `<书目录>/style/style-dna.md` 的风格档案骨架。

用法：
  python extract_style.py --input sample1.md sample2.txt
  python extract_style.py --input sample1.md --out path/to/style/style-dna.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from statistics import mean, median, stdev

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
DIALOGUE_RE = re.compile(r"(“[^”\n]*”|「[^」\n]*」)")


def cjk_len(text: str) -> int:
    return len(CJK_RE.findall(text))


def strip_headers(raw: str) -> str:
    text = raw.lstrip("\ufeff")
    if text.startswith("---"):
        parts = re.split(r"\r?\n---\r?\n", text, maxsplit=1)
        if len(parts) == 2:
            text = parts[1]
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
    return "\n".join(lines).strip()


def split_paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\r?\n+", text) if p.strip() and p.strip() != "---"]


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


def analyze_files(paths: list[Path]) -> dict:
    chunks: list[str] = []
    for p in paths:
        chunks.append(strip_headers(p.read_text(encoding="utf-8")))
    full_text = "\n\n".join(chunks)

    total_cjk = cjk_len(full_text)
    paragraphs = split_paragraphs(full_text)
    para_lens = [cjk_len(p) for p in paragraphs if cjk_len(p) > 0]

    narration = DIALOGUE_RE.sub("", full_text)
    narr_sents = split_sentences(narration)
    narr_sent_lens = [cjk_len(s) for s in narr_sents]

    dialogs = DIALOGUE_RE.findall(full_text)
    dialog_cjk = sum(cjk_len(d) for d in dialogs)
    short_dialogs = sum(1 for d in dialogs if cjk_len(d) <= 15)

    curved_q = full_text.count("“")
    corner_q = full_text.count("「")
    quote_style = "中文弯引号 “”" if curved_q >= corner_q else "直角引号 「」"

    per_k = (total_cjk / 1000.0) if total_cjk > 0 else 1.0
    short_para_ratio = sum(1 for x in para_lens if x <= 35) / len(para_lens) if para_lens else 0.0
    mid_para_ratio = sum(1 for x in para_lens if 36 <= x <= 160) / len(para_lens) if para_lens else 0.0
    long_para_ratio = sum(1 for x in para_lens if x > 160) / len(para_lens) if para_lens else 0.0
    para_cv = (stdev(para_lens) / mean(para_lens)) if len(para_lens) >= 2 and mean(para_lens) > 0 else 0.0

    return {
        "sources": [p.name for p in paths],
        "total_cjk": total_cjk,
        "paragraphs": len(para_lens),
        "avg_para_words": round(mean(para_lens), 1) if para_lens else 0.0,
        "median_para_words": round(median(para_lens), 1) if para_lens else 0.0,
        "para_cv": round(para_cv, 3),
        "short_para_ratio": round(short_para_ratio, 3),
        "mid_para_ratio": round(mid_para_ratio, 3),
        "long_para_ratio": round(long_para_ratio, 3),
        "avg_narration_sentence_words": round(mean(narr_sent_lens), 1) if narr_sent_lens else 0.0,
        "median_narration_sentence_words": round(median(narr_sent_lens), 1) if narr_sent_lens else 0.0,
        "dialogue_ratio": round(dialog_cjk / total_cjk, 3) if total_cjk > 0 else 0.0,
        "short_dialogue_ratio": round(short_dialogs / len(dialogs), 3) if dialogs else 0.0,
        "quote_style": quote_style,
        "punctuation_per_1k": {
            "period": round(full_text.count("。") / per_k, 2),
            "comma": round(full_text.count("，") / per_k, 2),
            "question": round((full_text.count("？") + full_text.count("?")) / per_k, 2),
            "exclamation": round((full_text.count("！") + full_text.count("!")) / per_k, 2),
            "em_dash": round(full_text.count("——") / per_k, 2),
            "ellipsis": round(full_text.count("……") / per_k, 2),
        },
    }


def render_markdown(data: dict) -> str:
    p = data["punctuation_per_1k"]
    now = datetime.now().strftime("%Y-%m-%d")
    sources = "、".join(data["sources"])
    return f"""# 本书文风 DNA 档案（Style DNA）

- **更新日期**：{now}
- **样本来源**（仅提取统计与技法特征，绝不抄袭情节与原句）：{sources}（合计 {data['total_cjk']} 汉字）
- **基线定位**：沉浸白描・质感剧情流（单章 3,500–4,000 字，零评述效果）

---

## 一、客观节奏与标点指标（由 `extract_style.py` 提取）

| 维度 | 样章实测值 | 写作执行建议 |
| :--- | :--- | :--- |
| 段落均长 / 中位 | {data['avg_para_words']} 字 / {data['median_para_words']} 字 | 保持自然段落呼吸感，不退化为电报体 |
| 段落长度变异系数（CV） | {data['para_cv']} | 维持长短段交错（警戒线 ≥ 0.18） |
| 段落分布（短 / 自然 / 长） | {data['short_para_ratio']*100:.1f}% / {data['mid_para_ratio']*100:.1f}% / {data['long_para_ratio']*100:.1f}% | 短段≤35字用于切镜与落点，自然段36–160字为主 |
| 叙述句均长 / 中位 | {data['avg_narration_sentence_words']} 字 / {data['median_narration_sentence_words']} 字 | 动作与环境嵌入连贯分句，避免过碎或断气长句 |
| 对白占比 / 短对白（≤15字） | {data['dialogue_ratio']*100:.1f}% / {data['short_dialogue_ratio']*100:.1f}% | 保持自然来回对话，杜绝长演讲说教 |
| 对话引号规范 | {data['quote_style']} | 全书统一，严禁混用 |
| 标点密度（每千字） | 句号 {p['period']} ｜ 逗号 {p['comma']} ｜ 问号 {p['question']} ｜ 叹号 {p['exclamation']} ｜ 破折号 {p['em_dash']} ｜ 省略号 {p['ellipsis']} | 叹号克制、旁白破折号全章 ≤ 2 |

---

## 二、主观技法指纹（Agent 精读样章后补齐，作者可随时增删）

- **叙事温度与视角距离**：（待补充，如：冷峻克制、贴身有限视角、零上帝评述）
- **细节与动作抓手**：（待补充，如：偏重器物触感、饭桌/谈判微表情、环境声响）
- **对话博弈习惯**：（待补充，如：借闲话套底牌、上位者话短留白、不点破潜台词）
- **场景转场与章末钩子**：（待补充，如：动作落点切镜、局势暗变留钩）
- **本书专属语域与额外禁词**：（待补充）
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="提取样章客观文风指标并生成 style-dna.md")
    parser.add_argument("--input", type=Path, nargs="+", required=True, help="1 个或多个样章文件路径")
    parser.add_argument("--out", type=Path, help="输出 Markdown 路径（不传则打印到控制台）")
    parser.add_argument("--json", action="store_true", help="输出 JSON 数据")
    args = parser.parse_args()

    for p in args.input:
        if not p.is_file():
            print(f"[ERROR] 样章不存在：{p}", file=sys.stderr)
            return 2

    data = analyze_files(args.input)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0

    md = render_markdown(data)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(md, encoding="utf-8")
        print(f"[OK] 已生成文风 DNA 档案：{args.out}")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
