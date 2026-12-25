#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从仓库内数据重新生成高频 1000 字清单与 Anki 卡片。

数据来源：
  - 高频1000字/1000字.tsv（编号、汉字、拼音、繁体、异体、部首、同音声旁、分组）
  - 部首与声旁分组.md（前 60 个常见部首的偏旁写法与含义提示）
"""
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(BASE, "高频1000字")
TSV = os.path.join(PACK, "1000字.tsv")
RAD_DOC = os.path.join(BASE, "部首与声旁分组.md")
LIST_MD = os.path.join(PACK, "1000字清单.md")
ANKI_TXT = os.path.join(PACK, "anki_1000字.txt")


def load_radicals():
    """从部首与声旁分组.md 的部首表中提取 康熙部首 -> (常用偏旁, 含义)。"""
    info = {}
    with open(RAD_DOC, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|", line)
            if m:
                info[m.group(1)] = (m.group(2), m.group(3))
    return info


def load_rows():
    with open(TSV, encoding="utf-8") as f:
        header = next(f).rstrip("\n").split("\t")
        assert header[:9] == ["编号", "汉字", "拼音", "繁体", "异体", "部首", "同音声旁", "声旁读音", "分组"], header
        return [line.rstrip("\n").split("\t") for line in f if line.strip()]


def gen_list(rows):
    md = [
        "# 高频 1000 字学习清单",
        "",
        "依据《通用规范汉字表》编号顺序（1–1000，按常用度排列）分成 10 组，每组 100 字。",
        "按研究数据，掌握 1000 字约可覆盖 **89%** 的日常中文文本，是第一阶段最有性价比的目标。",
        "",
        "字段说明：",
        "- **部首**：采用康熙部首（依据 Wikimedia Commons CCD 部件表）；常见偏旁写法见 [部首与声旁分组](../部首与声旁分组.md)。",
        "- **同音声旁**：按「部件为规范汉字且去声调读音与整字一致」推断，供形声字联想参考，并非权威字源标注。",
        "- 繁体 / 异体字段为空表示无对应项；多个值以 `|` 分隔。",
        "",
        "## 目录",
        "",
    ]
    for g in range(1, 11):
        md.append(f"- [第 {g:02d} 组（{(g-1)*100+1:04d}–{g*100:04d}）](#g{g:02d})")
    md.append("")
    for g in range(1, 11):
        lo, hi = (g - 1) * 100 + 1, g * 100
        md += [
            f'<a id="g{g:02d}"></a>',
            f"## 第 {g:02d} 组（{lo:04d}–{hi:04d}）",
            "",
            "| 编号 | 汉字 | 拼音 | 繁体 | 异体 | 部首 | 同音声旁 |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for row in rows[g * 100 - 100:g * 100]:
            md.append("| " + " | ".join(row[:7]) + " |")
        md.append("")
    with open(LIST_MD, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md))
    print("wrote", LIST_MD)


def gen_anki(rows, radicals):
    with open(ANKI_TXT, "w", encoding="utf-8", newline="\n") as f:
        for num, ch, py, trad, var, sec, ph, ph_py, grp in rows:
            parts = [f"拼音：{py}" if py else ""]
            if trad:
                parts.append(f"繁体：{trad}")
            if var:
                parts.append(f"异体：{var}")
            if sec:
                form, meaning = radicals.get(sec, (sec, ""))
                parts.append(f"部首：{sec}（{form}）{meaning}" if meaning else f"部首：{sec}（{form}）")
            if ph:
                parts.append(f"声旁：{ph}（{ph_py}）" if ph_py else f"声旁：{ph}")
            parts.append(f"编号：{num} · {grp}")
            f.write("\t".join([ch, "；".join(x for x in parts if x),
                               f"Hanzi::1000::{grp}", ""]) + "\n")
    print("wrote", ANKI_TXT)


if __name__ == "__main__":
    radicals = load_radicals()
    rows = load_rows()
    assert len(rows) == 1000, f"expected 1000 rows, got {len(rows)}"
    gen_list(rows)
    gen_anki(rows, radicals)
