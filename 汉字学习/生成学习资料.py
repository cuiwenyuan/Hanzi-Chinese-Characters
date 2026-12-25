#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从仓库内数据重新生成高频 1000 字清单、Anki 卡片与分级阅读路径。

数据来源：
  - 高频1000字/1000字.tsv（编号、汉字、拼音、繁体、异体、部首、同音声旁、分组）
  - 部首与声旁分组.md（前 60 个常见部首的偏旁写法与含义提示）
  - 通用规范汉字表/通用规范汉字表_文本.txt（8105 字编号，用作字频近似顺序）
  - 仓库内 6 部读本的简体版正文
  - 经/<经名>/<拼音>_data.py（十三经进阶参考，独立小节，不影响原 6 部统计）
"""
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
PACK = os.path.join(BASE, "高频1000字")
TSV = os.path.join(PACK, "1000字.tsv")
RAD_DOC = os.path.join(BASE, "部首与声旁分组.md")
TABLE = os.path.join(ROOT, "通用规范汉字表", "通用规范汉字表_文本.txt")
LIST_MD = os.path.join(PACK, "1000字清单.md")
ANKI_TXT = os.path.join(PACK, "anki_1000字.txt")
READING_MD = os.path.join(BASE, "分级阅读路径.md")

# (展示名, 从 汉字学习/ 出发的相对链接, 相对仓库根的路径)
READERS = [
    ("三字经", "../三字经/三字经_简体版.md", "三字经/三字经_简体版.md"),
    ("千字文", "../千字文/千字文_简体版.md", "千字文/千字文_简体版.md"),
    ("百家姓", "../百家姓/百家姓_简体版.md", "百家姓/百家姓_简体版.md"),
    ("弟子规", "../弟子规/弟子规_简体版.md", "弟子规/弟子规_简体版.md"),
    ("儿歌童谣选", "../儿歌童谣/儿歌童谣选.md", "儿歌童谣/儿歌童谣选.md"),
    ("上海童谣选", "../儿歌童谣/上海童谣选.md", "儿歌童谣/上海童谣选.md"),
]

# 十三经进阶经典（独立于上方 6 部启蒙读本，单独统计展示）
JING_READERS = [
    ("周易", "zhouyi"),
    ("尚书", "shangshu"),
    ("诗经", "shijing"),
    ("周礼", "zhouli"),
    ("仪礼", "yili"),
    ("礼记", "liji"),
    ("左传", "zuozhuan"),
    ("公羊传", "gongyangzhuan"),
    ("谷梁传", "guliangzhuan"),
    ("论语", "lunyu"),
    ("孝经", "xiaojing"),
    ("尔雅", "erya"),
    ("孟子", "mengzi"),
]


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


def stats_readers():
    """按《通用规范汉字表》编号统计各读本用字，返回按平均字频升序排列的结果。"""
    idx = {}
    with open(TABLE, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = line.rstrip("\n").split("\t")
            if len(r) > 1:
                idx[r[1]] = int(r[0])
    out = []
    for title, link, rel in READERS:
        s = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        # 仅统计正文韵句/读本句子：跳过 Markdown 标题、引用说明、性质标注与分隔线，
        # 避免出处/版权声明等非正文字混入字频统计
        body_lines = []
        for ln in s.splitlines():
            st = ln.strip()
            if not st or st.startswith(("#", ">", "|", "*", "---", "**")):
                continue
            body_lines.append(ln)
        hz = [c for c in "\n".join(body_lines) if "\u4e00" <= c <= "\u9fff"]
        u = sorted(set(hz))
        inside = [c for c in u if c in idx]
        out.append({
            "title": title, "link": link, "total": len(hz), "uniq": len(u),
            "in_table": len(inside), "avg": sum(idx[c] for c in inside) / len(inside),
            "t500": sum(1 for c in u if idx.get(c, 99999) <= 500),
            "t1000": sum(1 for c in u if idx.get(c, 99999) <= 1000),
            "t2000": sum(1 for c in u if idx.get(c, 99999) <= 2000),
            "t3500": sum(1 for c in u if idx.get(c, 99999) <= 3500),
            "out": [c for c in u if c not in idx],
        })
    return sorted(out, key=lambda x: x["avg"])


def gen_reading_path(data):
    pct = lambda a, b: f"{a / b * 100:.1f}%"
    all_out = sorted({c for b in data for c in b["out"]})
    out_by_book = [f"- `{b['title']}`：`{'、'.join(b['out'])}`" for b in data if b["out"]]
    md = [
        "# 分级阅读路径",
        "",
        f"结合文章「尽早阅读、多多阅读」与「先认读后书写」的建议，对仓库现有 {len(data)} 部读本做字频统计，",
        "给出一条可以跟着 [高频 1000 字学习清单](高频1000字/1000字清单.md) 推进的阅读路线。",
        "",
        "## 统计方法",
        "",
        "- 以《通用规范汉字表》编号 1–8105 作为常用度近似顺序（编号越小越常用）。",
        "- 统计每部读本的汉字总数、去重字数、表内字数、前 500 / 1000 / 2000 / 3500 字覆盖数，以及表外字。",
        "- 只统计正文句子行（跳过 Markdown 标题、拼音注音行以外的引用/性质说明、表格与分隔线）；重复字在覆盖率中只计一次。",
        "",
        "## 读本总览（按平均字频由易到难）",
        "",
        "| 顺序 | 读本 | 汉字数 | 去重字数 | 平均字频序号 | 前 1000 字占比 | 一级字表占比 | 表外字 |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for i, b in enumerate(data, 1):
        md.append(f"| {i} | [{b['title']}]({b['link']}) | {b['total']} | {b['uniq']} | "
                  f"{b['avg']:.0f} | {pct(b['t1000'], b['uniq'])} | {pct(b['t3500'], b['uniq'])} | "
                  f"{len(b['out'])} |")
    md += [
        "",
        "> 排序口径：平均字频序号越小，说明整体用字越常用。下方「推荐阅读路线」在此基础上还考虑了",
        "> 口语贴近度、篇幅与复现率，因此顺序与表格略有调整。",
        "",
        "## 详细覆盖数据",
        "",
        "| 读本 | 表内字数 | 前 500 字 | 前 1000 字 | 前 2000 字 | 一级字表（前 3500） | 表外字 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for b in data:
        md.append(f"| {b['title']} | {b['in_table']} | {b['t500']} | {b['t1000']} | "
                  f"{b['t2000']} | {b['t3500']} | {'、'.join(b['out']) if b['out'] else '无'} |")
    md += [
        "",
        "## 推荐阅读路线",
        "",
        "文章指出：学会 1000 字约覆盖日常文本 89%，2000 字约 97%；",
        "同时新词需要 10–30 次不同语境的复现才能真正掌握。因此建议「按组学字 + 同步复读」而非学完再读。",
        "",
        "| 学习阶段 | 建议阅读材料 | 用法 |",
        "| --- | --- | --- |",
        "| 第 1–3 组（1–300 字） | 《弟子规》开篇（总叙、入则孝）、《儿歌童谣选》开篇章节、《三字经》开头 | 只求认读，遇到已学字圈出，不逐字查词 |",
        "| 第 4–6 组（301–600 字） | 《弟子规》通读、《三字经》通读、《儿歌童谣选》通读 | 每读完一篇，把反复出现的字加入 SRS 卡片 |",
        "| 第 7–10 组（601–1000 字） | 《上海童谣选》、《百家姓》 | 对照简繁版；童谣中的沪语字单独标注，不要求全部掌握 |",
        "| 1000 字之后 | 《千字文》 | 1000 字不重复，生僻字较集中，适合当作进阶认读与字形巩固材料 |",
        "",
        "### 阅读时的三个动作",
        "",
        "1. **认读优先**：先读拼音与字义，不要求凭记忆默写（文章援引 Ke 1996：认读能力先于书写发展）。",
        "2. **语境复现**：同一字在儿歌、蒙学、童谣中多次出现时，记录其不同用法，逐步建立语感。",
        "3. **只把高频字加入 SRS**：间隔重复适合「维持」已理解的字，不宜把大量陌生字直接堆成卡片。",
        "",
        "## 表外字提示",
        "",
        f"以下几字不在 8105 字规范表内（多为异体、古字或方言用字），阅读时按注释理解即可：",
        "",
        "`" + "`、`".join(all_out) + "`",
        "",
        "分部出处：",
        "",
    ] + out_by_book + [
        "",
        "## 每日安排示例（约 40–50 分钟）",
        "",
        "对应文章第 06 节的分层流程，直接用本仓库资料执行：",
        "",
        "| 时段 | 时长 | 做什么 | 用哪个文件 |",
        "| --- | --- | --- | --- |",
        "| 复习 | 10 分钟 | 完成 Anki 到期卡片 | `高频1000字/anki_1000字.txt` |",
        "| 学新字 | 15–20 分钟 | 按部件分析 3–5 个新字，手写几遍 | `高频1000字/1000字清单.md`、`部首与声旁分组.md` |",
        "| 阅读 | 10–15 分钟 | 读一段对应阶段的读本，留意刚学过的字 | 见上方推荐路线 |",
        "| 制卡 | 5 分钟 | 为今天的新字与阅读中反复出现的字补充卡片 | `高频1000字/anki_1000字.txt` |",
    ]
    md += gen_jing_reference_section()
    with open(READING_MD, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md) + "\n")
    print("wrote", READING_MD)


def load_jing_phrases(name, py):
    """从 经/<经名>/<拼音>_data.py 读取纯正文短语（不依赖 pypinyin）。"""
    dpath = os.path.join(ROOT, "经", name, f"{py}_data.py")
    ns = {}
    with open(dpath, encoding="utf-8") as f:
        exec(compile(f.read(), dpath, "exec"), ns)
    if "PHRASES" in ns:
        return list(ns["PHRASES"])
    return [p for _, _, items in ns["SECTIONS"] for p in items if isinstance(p, str)]


def stats_jing_readers():
    """单独统计十三经纯经文字频（不改动 stats_readers 行为）。"""
    idx = {}
    with open(TABLE, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = line.rstrip("\n").split("\t")
            if len(r) > 1:
                idx[r[1]] = int(r[0])
    out = []
    for name, py in JING_READERS:
        phrases = load_jing_phrases(name, py)
        hz = [c for p in phrases for c in p]
        u = sorted(set(hz))
        inside = [c for c in u if c in idx]
        out.append({
            "title": name,
            "link": f"../经/{name}/{name}_简体版.md",
            "readme": f"../经/{name}/README.md",
            "total": len(hz), "uniq": len(u),
            "in_table": len(inside),
            "avg": sum(idx[c] for c in inside) / len(inside),
            "t1000": sum(1 for c in u if idx.get(c, 99999) <= 1000),
            "t3500": sum(1 for c in u if idx.get(c, 99999) <= 3500),
            "out_n": len([c for c in u if c not in idx]),
        })
    return sorted(out, key=lambda x: x["avg"])


def gen_jing_reference_section():
    data = stats_jing_readers()
    pct = lambda a, b: f"{a / b * 100:.1f}%"
    md = [
        "",
        "## 进阶经典阅读参考（十三经）",
        "",
        "上表与路线针对高频字表阶段的 6 部启蒙/童谣读本；完成 1000 字认读并通读《千字文》后，",
        "如希望进入儒家经典本体，可参阅 [经/](../经/README.md) 下的「十三经」注音读本（纯经文无现代注译，短语 + 整句拼音）。",
        "十三经属上古至中古汉语文献，生僻字、通假字、词类活用与古代礼制名物远多于蒙学，**注音仅供正音诵读辅助，不能替代注疏与训诂**。",
        "下表直接读取各部 `*_data.py` 的纯正文短语统计（不含标题与注音字母）：",
        "",
        "| 字频顺序 | 经典 | 正文汉字数 | 去重字数 | 平均字频序号 | 前 1000 字占比 | 一级字表占比 | 表外字种数 |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for i, b in enumerate(data, 1):
        md.append(f"| {i} | [{b['title']}]({b['link']}) | {b['total']} | {b['uniq']} | "
                  f"{b['avg']:.0f} | {pct(b['t1000'], b['uniq'])} | {pct(b['t3500'], b['uniq'])} | {b['out_n']} |")
    md += [
        "",
        "> 排序口径：同启蒙读本，按去重字的平均《通用规范汉字表》序号升序排列。但十三经的难度更多来自",
        "> 古汉语句式、通假与义理深度，不能仅按常用字覆盖率判断阅读先后，建议参考以下进阶顺序：",
        "",
        "1. **伦理入门**：《孝经》→《论语》（篇幅短、近口语）；",
        "2. **诗与散文**：《诗经》（先国风后雅颂）→《孟子》；",
        "3. **易理与古史攻坚**：《周易》（先卦爻辞后易传）→《尚书》（注意古文二十五篇公案）；",
        "4. **三礼制度**：《仪礼》→《礼记》→《周礼》；",
        "5. **春秋三传**：《左传》→《谷梁传》→《公羊传》（后两者可与《左传》史实对读）；",
        "6. **随查工具书**：《尔雅》（训诂与名物词典，读其他经遇到古词随时翻检）。",
        "",
        "> 字数口径说明：上表「正文汉字数」仅计简体纯正文短语汉字（如《孝经》1,800 字），因此与启蒙读本简版 Markdown 按行粗略过滤的统计口径不同，不可横向直接相加比较。",
    ]
    return md


if __name__ == "__main__":
    radicals = load_radicals()
    rows = load_rows()
    assert len(rows) == 1000, f"expected 1000 rows, got {len(rows)}"
    gen_list(rows)
    gen_anki(rows, radicals)
    gen_reading_path(stats_readers())
