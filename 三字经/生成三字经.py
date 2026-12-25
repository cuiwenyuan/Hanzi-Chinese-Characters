#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成三字经简体版和繁体版Markdown文档
格式：短语 + 整句拼音，每2句一组排成一行（人之初 rén zhī chū 性本善 xìng běn shàn）
"""

from sanzijing_data import SANZIJING_DATA
from opencc import OpenCC


def build_pair_line(pair):
    """将一组(2句)按「短语 拼音」交替拼接，组间双空格分隔。

    pair: [(句1, 拼音1), (句2, 拼音2)]
    返回: '人之初 rén zhī chū  性本善 xìng běn shàn'
    """
    parts = []
    for sent, pin in pair:
        parts.append(f'{sent} {pin}')
    return '  '.join(parts)


def generate_markdown(data, title, version_label, intro_text, is_traditional=False):
    """生成markdown文档（短语-拼音格式）"""
    md_lines = []

    md_lines.append(f'# {title}')
    md_lines.append('')
    md_lines.append(f'> **{version_label}**')
    md_lines.append('')
    md_lines.append(intro_text)
    md_lines.append('')
    md_lines.append('全文三字一句，两句一韵，朗朗上口，便于记诵。')
    md_lines.append('')
    total_chars = len(data) * 3
    md_lines.append(f'**全文共 {len(data)} 句，{total_chars} 字**')
    md_lines.append('')
    md_lines.append('格式说明：每个三字短语作为一个整体，其后紧跟该句拼音，再接下一短语；每两句为一组排成一行。')
    md_lines.append('')
    md_lines.append('---')
    md_lines.append('')

    # 篇章划分
    sections = [
        ('教育篇', '论述教育的重要性', 0, 28),
        ('常识篇', '介绍天文地理、人伦纲常等基础知识', 28, 120),
        ('典籍篇', '介绍古代经典著作', 120, 200),
        ('历史篇', '概述中国历史朝代更迭', 200, 380),
        ('勤学篇', '列举古人勤学典范，勉励后学', 380, len(data)),
    ]

    for section_name, section_desc, start, end in sections:
        section_data = data[start:end]
        md_lines.append(f'## {section_name}')
        md_lines.append('')
        md_lines.append(f'*{section_desc}*')
        md_lines.append('')

        # 每2句一组，一组一行
        for j in range(0, len(section_data), 2):
            pair = section_data[j:j + 2]
            md_lines.append(build_pair_line(pair))
            md_lines.append('')

        md_lines.append('---')
        md_lines.append('')

    # 附录
    md_lines.append('## 附录')
    md_lines.append('')
    md_lines.append('### 三字经简介')
    md_lines.append('')
    md_lines.append('《三字经》与《百家姓》、《千字文》并称为"三百千"，是古代汉文化的启蒙经典。')
    md_lines.append('')
    md_lines.append('### 作者')
    md_lines.append('')
    md_lines.append('相传为南宋**王应麟**（1223-1296）所作，后世有所增补。')
    md_lines.append('')
    md_lines.append('### 价值')
    md_lines.append('')
    md_lines.append('- 中国古代蒙学教材的代表作')
    md_lines.append('- 内容涵盖文学、历史、哲学、天文地理等')
    md_lines.append('- 核心思想包括"仁、义、诚、敬、孝"')
    md_lines.append('- 被联合国教科文组织列入《世界儿童道德教育丛书》')
    md_lines.append('')
    md_lines.append('### 主要内容')
    md_lines.append('')
    md_lines.append('1. **教育篇**：论述教育的重要性，强调从小学习和专心致志')
    md_lines.append('2. **常识篇**：介绍天文地理、人伦纲常、日常生活等基础知识')
    md_lines.append('3. **典籍篇**：介绍四书五经等古代经典著作')
    md_lines.append('4. **历史篇**：从三皇五帝到明清，概述中国历史朝代更迭')
    md_lines.append('5. **勤学篇**：列举古人勤学典范，勉励后学')
    md_lines.append('')

    return '\n'.join(md_lines)


def main():
    cc = OpenCC('s2t')

    print('正在生成简体版（短语-拼音格式）...')
    simplified_md = generate_markdown(
        SANZIJING_DATA,
        '三字经',
        '简体版（短语-拼音）',
        '《三字经》是中国传统启蒙教材，相传为南宋王应麟所作。'
    )
    with open('三字经_简体版.md', 'w', encoding='utf-8') as f:
        f.write(simplified_md)
    print('✅ 简体版已生成: 三字经_简体版.md')

    print('正在生成繁体版（短语-拼音格式）...')
    traditional_data = []
    for sentence, pinyin in SANZIJING_DATA:
        traditional_data.append((cc.convert(sentence), pinyin))

    traditional_md = generate_markdown(
        traditional_data,
        '三字經',
        '繁體版（短語-拼音）',
        '《三字經》是中國傳統啟蒙教材，相傳為南宋王應麟所作。'
    )
    with open('三字经_繁体版.md', 'w', encoding='utf-8') as f:
        f.write(traditional_md)
    print('✅ 繁体版已生成: 三字经_繁体版.md')

    print(f'\n📊 统计信息: 总句数 {len(SANZIJING_DATA)}，总字数 {len(SANZIJING_DATA) * 3}')


if __name__ == '__main__':
    main()
