#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 常见字.tsv 重新生成 常见字清单.md，并做数据完整性校验。

数据来源：oraclebonescript.dev（文字内容 CC BY-SA 4.0，署名「甲骨文·文字文化」）
字形字/分类/详情页/SVG 链接均按原站条目保留，本仓库不分发字形图片。
"""
import collections
import os

BASE = os.path.dirname(os.path.abspath(__file__))
TSV = os.path.join(BASE, "常见字.tsv")
OUT = os.path.join(BASE, "常见字清单.md")

HEADER = ["序号", "规范表编号", "现代字", "字形字", "拼音", "大类", "小类", "部首", "六书", "结构",
          "释义", "象形提示", "深度解读摘要", "解读深度", "释读状态", "详情页", "字形SVG", "最后更新", "内容许可"]
GROUP_ORDER = ["自然万象", "生物", "人与身体", "衣食住行", "器物", "文明秩序", "其他"]


def load_rows():
    with open(TSV, encoding="utf-8") as f:
        header = next(f).rstrip("\n").split("\t")
        assert header == HEADER, f"header mismatch: {header}"
        rows = [line.rstrip("\n").split("\t") for line in f if line.strip()]
    assert all(len(r) == len(HEADER) for r in rows), "column count mismatch"
    assert [int(r[0]) for r in rows] == list(range(1, len(rows) + 1)), "sequence mismatch"
    assert len({(r[1], r[3]) for r in rows}) == len(rows), "duplicate (table num, glyph char) entry"
    return rows


def clip(s, n=70):
    s = s.strip()
    return s if len(s) <= n else s[:n].rstrip("，,；;。 ") + "…"


def main():
    rows = load_rows()
    by_group = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        by_group[r[5]][r[6]].append(r)

    deep = sum(1 for r in rows if r[13] == "深度解读")
    status = collections.Counter(r[14] for r in rows)
    md = [
        "# 甲骨文字库 · 常见字清单",
        "",
        f"收录 **{len(rows)} 个常见字**，覆盖 7 大类、{sum(len(v) for v in by_group.values())} 个小类；"
        f"其中 **{deep} 字**为站点深度解读页，其余为轻量条目。",
        "",
        "筛选口径：与 [通用规范汉字表](../通用规范汉字表/README.md) 前 500 字相交的甲骨字条目，"
        "并纳入站点首页全部深度解读字。按规范汉字表编号升序排列，便于配合 [高频 1000 字清单](../汉字学习/高频1000字/1000字清单.md) 同步学习。",
        "",
        "> **重要提示**：站点甲骨文字形为现代字体（方正甲骨文）重绘，**不是拓片或摹本**，"
        "也不含《甲骨文合集》等著录号；271 字标注「未单独考释」，仅供入门了解字形演变，不可作为学术引证依据。",
        "> 本目录不分发字形图片，仅保留原页与 SVG 引用链接；释义与解读文字版权及署名见 [README](README.md)。",
        "",
        "## 分类目录",
        "",
    ]
    anchors = {}
    for gi, g in enumerate(GROUP_ORDER, 1):
        cats = by_group.get(g, {})
        if not cats:
            continue
        links = []
        for ci, c in enumerate(cats, 1):
            anchors[(g, c)] = f"g{gi}c{ci}"
            links.append(f"[{c}](#{anchors[(g, c)]})")
        md.append(f"- **{g}**（{sum(len(v) for v in cats.values())} 字）：" + "、".join(links))
    md += [
        "",
        "## 释读状态分布",
        "",
        "| 状态 | 字数 | 含义 |",
        "| --- | ---: | --- |",
        f"| 已释 | {status['已释']} | 字形与字义有明确释读依据 |",
        f"| 有异说 | {status['有异说']} | 学界存在不同释读意见 |",
        f"| 未单独考释 | {status['未单独考释']} | 站点未逐字考释，依字体码位对应楷书字，不代表已有定论 |",
        "",
        "## 字表",
        "",
    ]
    for g in GROUP_ORDER:
        cats = by_group.get(g, {})
        if not cats:
            continue
        md += [f"### {g}", ""]
        for c, items in cats.items():
            md += [
                f'<a id="{anchors[(g, c)]}"></a>',
                f"#### {c}（{len(items)} 字）",
                "",
                "| 序号 | 现代字 | 字形字 | 拼音 | 规范表编号 | 六书 | 释读状态 | 象形提示 / 解读摘要 | 释义（节选） | 原页 |",
                "| ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
            ]
            for r in items:
                brief = clip(r[12] or r[11], 60)
                meaning = clip(r[10], 55) if r[10] else "—"
                md.append(f"| {r[0]} | [{r[2]}]({r[15]}) | {r[3]} | {r[4]} | {r[1] or '—'} | "
                          f"{r[8] or '—'} | {r[14]} | {brief or '—'} | {meaning} | [查看]({r[15]}) |")
            md.append("")
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md).rstrip() + "\n")
    print("wrote", OUT, "rows", len(rows))


if __name__ == "__main__":
    main()
