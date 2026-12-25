#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从纯索引 TSV 重新生成 5 级可读清单、全量总索引，并生成带完整署名的深读精选页。

数据边界（A 方案）：
  - 5 级主 TSV 与清单仅含纯索引事实字段（编号、字、拼音、页面类型、原页 URL），不复制源站分类、
    第三方词典释义或 makemeahanzi（LGPL-3.0+）字段，也不分发字形图片。
  - 仅 34 篇深度叙事页中属于源站原创撰写的「象形提示」与「深度解读摘要」单独存放在
    《深读精选_34篇》中，整体依 CC BY-SA 4.0 授权并附完整署名与修改说明。
"""
import os

BASE = os.path.dirname(os.path.abspath(__file__))

# (级别号, 级别名称, TSV 文件名, 清单 MD 文件名, 本级收录口径说明)
LEVELS = [
    (1, "常见字", "第1级_常见字.tsv", "第1级_常见字清单.md",
     "《通用规范汉字表》前 500 号对应的全部甲骨字条目（288 条，含同编号简繁/双页异形），以及全部 34 篇深度叙事解读中尚未落入前 500 号的 7 个条目。"),
    (2, "高频扩展字", "第2级_高频扩展字.tsv", "第2级_高频扩展字清单.md",
     "第 1 级未覆盖部分中，对应《通用规范汉字表》第 501–1000 号的甲骨字（与第 1 级互斥）。"),
    (3, "常用字", "第3级_常用字.tsv", "第3级_常用字清单.md",
     "第 1、2 级未覆盖部分中，对应《通用规范汉字表》第 1001–3500 号（一级字表其余部分）的甲骨字。"),
    (4, "次常用字", "第4级_次常用字.tsv", "第4级_次常用字清单.md",
     "前述级别未覆盖部分中，对应《通用规范汉字表》第 3501–6500 号（二级字表）的甲骨字。"),
    (5, "生僻与表外字", "第5级_生僻与表外字.tsv", "第5级_生僻与表外字清单.md",
     "前述级别未覆盖部分中，对应《通用规范汉字表》第 6501–8105 号（三级字表）的字（46 条），以及不在规范表内的古字、异体与表外字（211 条）。"),
]

INDEX_HEADER = ["序号", "规范表编号", "现代字", "字形字", "拼音", "页面类型", "详情页"]
DEEP_TSV_NAME = "深读精选_34篇.tsv"
DEEP_MD_NAME = "深读精选_34篇.md"
DEEP_HEADER = ["序号", "规范表编号", "现代字", "拼音", "象形提示", "深度解读摘要", "原页URL", "作者署名", "内容许可"]
CREATOR = "甲骨文·文字文化（oraclebonescript.dev）"
LICENSE_LABEL = "CC BY-SA 4.0（https://creativecommons.org/licenses/by-sa/4.0/）"
LICENSE_URI = "https://creativecommons.org/licenses/by-sa/4.0/"
SOURCE_SITE = "https://oraclebonescript.dev/"
HISTORY_URI = "https://github.com/cuiwenyuan/Hanzi-Chinese-Characters/commits/main/%E7%94%B2%E9%AA%A8%E6%96%87%E5%AD%97%E5%BA%93"


def load_index(tsv_name):
    path = os.path.join(BASE, tsv_name)
    with open(path, encoding="utf-8", newline="") as f:
        header = next(f).rstrip("\n").split("\t")
        assert header == INDEX_HEADER, f"header mismatch in {tsv_name}: {header}"
        rows = [line.rstrip("\n").split("\t") for line in f if line.strip()]
    assert all(len(r) == len(INDEX_HEADER) for r in rows), f"column count mismatch in {tsv_name}"
    assert [int(r[0]) for r in rows] == list(range(1, len(rows) + 1)), f"sequence mismatch in {tsv_name}"
    assert all(r[5] in ("深度叙事页", "字库条目页") for r in rows), f"bad page type in {tsv_name}"
    assert len({r[6] for r in rows}) == len(rows), f"duplicate detail URL in {tsv_name}"
    return rows


def load_deep():
    path = os.path.join(BASE, DEEP_TSV_NAME)
    with open(path, encoding="utf-8", newline="") as f:
        header = next(f).rstrip("\n").split("\t")
        assert header == DEEP_HEADER, f"header mismatch in {DEEP_TSV_NAME}: {header}"
        rows = [line.rstrip("\n").split("\t") for line in f if line.strip()]
    assert len(rows) == 34, f"expected 34 deep excerpts, got {len(rows)}"
    assert all(len(r) == len(DEEP_HEADER) for r in rows), "deep TSV column count mismatch"
    assert [int(r[0]) for r in rows] == list(range(1, 35)), "deep sequence mismatch"
    assert all(r[4] and r[5] and r[6].startswith(SOURCE_SITE) for r in rows), "empty deep field"
    assert all(r[7] == CREATOR and r[8] == LICENSE_LABEL for r in rows), "deep attribution/license mismatch"
    assert len({r[6] for r in rows}) == len(rows), "duplicate deep URL"
    return rows


def gen_deep_md(deep_rows):
    out = [
        "# 甲骨深读精选（34 篇）· 字源文字摘录",
        "",
        "> **许可声明（本文件整体适用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)）**",
        "> 本文件中的「象形提示」与「深度解读摘要」摘录自 [甲骨文·文字文化（oraclebonescript.dev）](" + SOURCE_SITE + ")，",
        "> 创作者为 **甲骨文·文字文化（oraclebonescript.dev）**，依 **[知识共享 署名—相同方式共享 4.0 国际许可协议（CC BY-SA 4.0）](https://creativecommons.org/licenses/by-sa/4.0/)** 授权。",
        "> 许可全文见 <https://creativecommons.org/licenses/by-sa/4.0/legalcode.zh-hans> 或本仓库 [`../LICENSES/CC-BY-SA-4.0.txt`](../LICENSES/CC-BY-SA-4.0.txt)。",
        "",
        "## 署名、来源与修改记录（依 CC BY-SA 4.0 第 3(a) 条）",
        "",
        f"- **创作者/署名**：{CREATOR}（各条目原页 URL 见下表及「原页」列，可作为逐条署名链接）。",
        "- **版权与许可标识**：原站声明「本站撰写的文字」采用 CC BY-SA 4.0（见原站 [关于本站](https://oraclebonescript.dev/about) 与 [DMCA 说明](https://oraclebonescript.dev/dmca)）；本文件未添加任何额外的版权限制或不同许可条款。",
        "- **免责声明说明**：原站字源内容仅供文化参考，本站不对学术准确性作担保；古文字释读存在学术争议。",
        "- **修改标识与修改内容**：",
        "  - 「象形提示」：取自原站首页对应深度卡片的中文副标题，文字未改动。",
        "  - 「深度解读摘要」：取自对应原页正文开头的简介文字，**删去了原页固定模板尾句**，未改写观点、未增删正文事实；其余正文故事未收录。",
        f"  - **先前修改/改编记录**：本仓库对这些摘录的历次版本变更记录见 Git 提交历史：<{HISTORY_URI}>；原页自身的最新版本以原 URL 实时内容为准。",
        "- **不暗示背书**：本文件为民间学习整理索引，与甲骨文·文字文化站点无隶属关系，原站并未对本仓库进行背书或官方授权认证（依 CC BY-SA 4.0 第 2(a)(6) 条声明）。",
        "- **相同方式共享与再分发提示**：如果你单独摘录、复制或改编下表中的「象形提示」「深度解读摘要」，请连同本声明（含署名、原页 URL、CC BY-SA 4.0 许可链接与上述修改说明）一并保留，并以 CC BY-SA 4.0 相同方式共享。字形图不在摘录范围内。",
        "",
        "## 目录",
        "",
    ]
    for i in range(0, len(deep_rows), 6):
        chunk = deep_rows[i:i + 6]
        out.append(" · ".join(f"[{r[2]}](#d{int(r[0]):02d})" for r in chunk))
    out += [
        "",
        "## 深读条目",
        "",
    ]
    for r in deep_rows:
        out += [
            f'<a id="d{int(r[0]):02d}"></a>',
            f"### {int(r[0]):02d}. {r[2]}（{r[3]}）",
            "",
            f"- **规范表编号**：{r[1] or '表外'}",
            f"- **象形提示**：{r[4]}",
            f"- **深度解读摘要**：{r[5]}",
            f"- **原页与署名**：「{r[2]}」字源解读，作者：{CREATOR}，原页：<{r[6]}>，许可：[CC BY-SA 4.0]({LICENSE_URI})",
            "",
        ]
    with open(os.path.join(BASE, DEEP_MD_NAME), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out).rstrip() + "\n")
    print("wrote", DEEP_MD_NAME, "rows", len(deep_rows))


def gen_level_md(lv, name, md_name, scope_desc, rows, all_rows_total):
    out_cnt = sum(1 for r in rows if not r[1])
    deep = sum(1 for r in rows if r[5] == "深度叙事页")
    nav = " · ".join(
        f"[第{l}级 {n}]({m})" if l != lv else f"**第{l}级 {n}（本级）**"
        for l, n, _, m, _ in LEVELS
    )
    md = [
        f"# 甲骨文字库 · 第 {lv} 级：{name}（纯索引）",
        "",
        f"本库共收录 **{all_rows_total}** 个互斥独立条目（分 5 级），本级共 **{len(rows)}** 条："
        f"其中深度叙事页 **{deep}** 条、不在《通用规范汉字表》内的表外字 **{out_cnt}** 条。",
        "",
        "**本级口径**：" + scope_desc,
        "",
        f"级别导航：{nav} ｜ [返回字库 README](README.md) ｜ [深读精选（34 篇）]({DEEP_MD_NAME}) ｜ [全量总索引.tsv](全量总索引.tsv)",
        "",
        "> **字形性质提示**：源站甲骨字形为现代字体（方正甲骨文）重绘，**不是拓片或摹本**，"
        "本清单不分发字形图片，仅提供到源站原页的索引链接。字源详情请到原页查看。",
        "> **许可说明**：本清单仅含汉字、拼音、规范表编号与原页 URL 等事实性索引字段，由本仓库按自建分级口径整理。",
        "",
        "## 检索表",
        "",
        "| 序号 | 现代字 | 字形字 | 拼音 | 规范表编号 | 页面类型 | 原页 |",
        "| ---: | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        md.append(f"| {r[0]} | {r[2] or '—'} | {r[3]} | {r[4]} | {r[1] or '表外'} | {r[5]} | [查看]({r[6]}) |")
    md.append("")
    with open(os.path.join(BASE, md_name), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md).rstrip() + "\n")
    print("wrote", md_name, "rows", len(rows))


def main():
    all_sets = []
    all_data = []
    for lv, name, tsv_name, md_name, scope_desc in LEVELS:
        rows = load_index(tsv_name)
        all_sets.append({r[6] for r in rows})
        all_data.append((lv, name, tsv_name, md_name, scope_desc, rows))

    flat_urls = [u for s in all_sets for u in s]
    assert len(flat_urls) == len(set(flat_urls)), "duplicate URLs across levels"
    total = sum(len(d[-1]) for d in all_data)
    assert total == 1320, f"expected 1320 total unique entries, got {total}"

    deep_rows = load_deep()
    deep_urls = {r[6] for r in deep_rows}
    index_deep_urls = {r[6] for d in all_data for r in d[-1] if r[5] == "深度叙事页"}
    assert deep_urls == index_deep_urls, "deep excerpts URLs must equal all 深度叙事页 URLs in index"
    assert len(index_deep_urls) == 34, f"expected 34 深度叙事页 in index, got {len(index_deep_urls)}"

    idx_path = os.path.join(BASE, "全量总索引.tsv")
    with open(idx_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("总序号\t级别\t级别名称\t规范表编号\t现代字\t字形字\t拼音\t页面类型\t详情页\n")
        seq = 0
        for lv, name, _, _, _, rows in all_data:
            for r in rows:
                seq += 1
                f.write("\t".join([
                    str(seq), str(lv), name, r[1], r[2], r[3], r[4], r[5], r[6],
                ]) + "\n")
    print("wrote 全量总索引.tsv rows", total)

    for lv, name, _, md_name, scope_desc, rows in all_data:
        gen_level_md(lv, name, md_name, scope_desc, rows, total)
    gen_deep_md(deep_rows)


if __name__ == "__main__":
    main()
