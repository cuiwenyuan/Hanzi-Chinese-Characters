#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成百家姓简体版和繁体版 Markdown 文档
格式参考三字经：每 4 字为一组（短语），其后紧跟整组拼音；每两组为一行，空格分隔。
例：赵钱孙李 zhào qián sūn lǐ  周吴郑王 zhōu wú zhèng wáng
"""

from pypinyin import pinyin, Style
from opencc import OpenCC
from baijiaxing_data import SINGLE, COMPOUND, PINYIN_CORRECTIONS


def group_pinyin(group):
    """取得一个 4 字组的拼音（逐字，带声调，应用姓氏特殊读音校正）"""
    syllables = []
    for ch in group:
        if ch in PINYIN_CORRECTIONS:
            syllables.append(PINYIN_CORRECTIONS[ch])
        else:
            syl = pinyin(ch, style=Style.TONE, heteronym=False)[0][0]
            syllables.append(syl)
    return ' '.join(syllables)


def build_pair_line(groups_with_pinyin):
    """将一组(最多2个) (组文本, 拼音) 拼接为一行：组 拼音  组 拼音"""
    parts = []
    for g, pin in groups_with_pinyin:
        parts.append(f'{g} {pin}')
    return '  '.join(parts)


def generate_markdown(single_data, compound_data, title, version_label, intro_text):
    """生成百家姓 markdown（短语-拼音格式）"""
    md_lines = []

    md_lines.append(f'# {title}')
    md_lines.append('')
    md_lines.append(f'> **{version_label}**')
    md_lines.append('')
    md_lines.append(intro_text)
    md_lines.append('')
    total_surnames = len(SINGLE) * 4 + len(COMPOUND) * 2
    md_lines.append(f'**共收录姓氏 {total_surnames} 个**（单姓 {len(SINGLE)*4} 个，复姓 {len(COMPOUND)*2} 个）')
    md_lines.append('')
    md_lines.append('格式说明：每 4 字为一组，其后紧跟该组拼音；每两组为一行。单姓每组含 4 个姓氏，复姓每组含 2 个复姓。')
    md_lines.append('')
    md_lines.append('---')
    md_lines.append('')

    # 单姓
    md_lines.append('## 单姓')
    md_lines.append('')
    md_lines.append('*单姓部分，每字为一个姓氏*')
    md_lines.append('')
    for j in range(0, len(single_data), 2):
        pair = single_data[j:j + 2]
        groups = [(g, group_pinyin(g)) for g in pair]
        md_lines.append(build_pair_line(groups))
        md_lines.append('')

    md_lines.append('---')
    md_lines.append('')

    # 复姓
    md_lines.append('## 复姓')
    md_lines.append('')
    md_lines.append('*复姓部分，每 2 字为一个姓氏*')
    md_lines.append('')
    for j in range(0, len(compound_data), 2):
        pair = compound_data[j:j + 2]
        # pair 中每个元素为 (组文本, 拼音)
        md_lines.append(build_pair_line(pair))
        md_lines.append('')

    md_lines.append('---')
    md_lines.append('')

    # 附录
    md_lines.append('## 附录')
    md_lines.append('')
    md_lines.append('### 百家姓简介')
    md_lines.append('')
    md_lines.append('《百家姓》是中国古代蒙学经典"三百千"之一，与《三字经》《千字文》并称，是一部关于中文姓氏的启蒙读物。')
    md_lines.append('')
    md_lines.append('### 起源')
    md_lines.append('')
    md_lines.append('成书于北宋初年，作者佚名。因宋代皇帝姓赵，故"赵"姓位列第一；"钱"为吴越国国王之姓，"孙"为吴越王妃之姓，"李"为南唐国姓，依次排列。')
    md_lines.append('')
    md_lines.append('### 编排特点')
    md_lines.append('')
    md_lines.append('- 全文以四言韵语写成，便于诵读记认')
    md_lines.append('- 姓氏排列并非按人口多寡，而是兼顾韵律与当时政治地位')
    md_lines.append('- 单姓为主，另收部分双字复姓')
    md_lines.append('')
    md_lines.append('### 文化意义')
    md_lines.append('')
    md_lines.append('- 集中体现了中国姓氏文化与传统宗族观念')
    md_lines.append('- 是研究中国姓氏源流、人口迁徙与家族史的重要资料')
    md_lines.append('- 至今仍是华人社会认知本族姓氏的基础启蒙文本')
    md_lines.append('')

    return '\n'.join(md_lines)


def main():
    cc = OpenCC('s2t')

    print('正在生成简体版（短语-拼音格式）...')
    simplified_md = generate_markdown(
        SINGLE, COMPOUND,
        '百家姓',
        '简体版（短语-拼音）',
        '《百家姓》是中国古代蒙学经典，收录常见中文姓氏，便于诵读记认。'
    )
    with open('百家姓_简体版.md', 'w', encoding='utf-8') as f:
        f.write(simplified_md)
    print('✅ 简体版已生成: 百家姓_简体版.md')

    print('正在生成繁体版（短语-拼音格式）...')
    traditional_single = [cc.convert(g) for g in SINGLE]
    traditional_compound = [(cc.convert(g), pin) for g, pin in COMPOUND]
    traditional_md = generate_markdown(
        traditional_single, traditional_compound,
        '百家姓',
        '繁體版（短語-拼音）',
        '《百家姓》是中國古代蒙學經典，收錄常見中文姓氏，便於誦讀記認。'
    )
    with open('百家姓_繁体版.md', 'w', encoding='utf-8') as f:
        f.write(traditional_md)
    print('✅ 繁体版已生成: 百家姓_繁体版.md')

    print(f'\n📊 统计信息: 单姓 {len(SINGLE)*4} 个，复姓 {len(COMPOUND)*2} 个，合计 {len(SINGLE)*4 + len(COMPOUND)*2} 个姓氏')


if __name__ == '__main__':
    main()
