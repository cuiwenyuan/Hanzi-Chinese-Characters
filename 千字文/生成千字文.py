#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成千字文简体版和繁体版 Markdown 文档
格式参考三字经/百家姓：每 4 字为一组（短语），其后紧跟整组拼音；每两组为一行，空格分隔。
例：天地玄黄 tiān dì xuán huáng  宇宙洪荒 yǔ zhòu hóng huāng
"""

from pypinyin import pinyin, Style
from opencc import OpenCC
from qianziwen_data import PHRASES, PINYIN_CORRECTIONS, SECTION_STARTS, SECTION_TITLES


def split_sections(phrases):
    """按 SECTION_STARTS 将短语列表分段，返回 [(标题, 描述, [短语...]), ...]
    分段边界依据简体 PHRASES 计算（SECTION_STARTS 为简体），再切分传入的短语列表。"""
    bounds = [PHRASES.index(start) for start in SECTION_STARTS]
    bounds.append(len(PHRASES))
    sections = []
    for i, (title, desc) in enumerate(SECTION_TITLES):
        start = bounds[i]
        end = bounds[i + 1]
        sections.append((title, desc, phrases[start:end]))
    return sections


def group_pinyin(group):
    """取得一个 4 字组的拼音（逐字，带声调，应用特殊读音校正）"""
    syllables = []
    for ch in group:
        if ch in PINYIN_CORRECTIONS:
            syllables.append(PINYIN_CORRECTIONS[ch])
        else:
            syl = pinyin(ch, style=Style.TONE, heteronym=False)[0][0]
            syllables.append(syl)
    return ' '.join(syllables)


def build_pair_line(groups_with_pinyin):
    """将一组(2个) (组文本, 拼音) 拼接为一行：组 拼音  组 拼音"""
    parts = []
    for g, pin in groups_with_pinyin:
        parts.append(f'{g} {pin}')
    return '  '.join(parts)


def generate_markdown(phrases, title, version_label, intro_text, is_traditional=False, cc=None):
    """生成千字文 markdown（短语-拼音格式）
    phrases 始终为简体；繁体版仅转换显示文字，拼音始终按简体计算（读音相同）。"""
    md_lines = []

    md_lines.append(f'# {title}')
    md_lines.append('')
    md_lines.append(f'> **{version_label}**')
    md_lines.append('')
    md_lines.append(intro_text)
    md_lines.append('')
    md_lines.append('全文四字一句，两句一韵，通篇押韵、对仗工整，是识字与习文的启蒙经典。')
    md_lines.append('')
    md_lines.append(f'**全文共 {len(phrases)} 句，{len(phrases) * 4} 字**（相传一千字无一重复）')
    md_lines.append('')
    md_lines.append('格式说明：每 4 字为一组，其后紧跟该组拼音；每两组为一行。')
    md_lines.append('')
    md_lines.append('---')
    md_lines.append('')

    sections = split_sections(phrases)
    for idx, (section_name, section_desc, sec_phrases) in enumerate(sections, 1):
        md_lines.append(f'## 第{idx}段·{section_name}')
        md_lines.append('')
        md_lines.append(f'*{section_desc}*')
        md_lines.append('')

        # 每2句一组，一组一行
        for j in range(0, len(sec_phrases), 2):
            pair = sec_phrases[j:j + 2]
            groups = []
            for g in pair:
                disp = cc.convert(g) if is_traditional else g
                groups.append((disp, group_pinyin(g)))
            md_lines.append(build_pair_line(groups))
            md_lines.append('')

        md_lines.append('---')
        md_lines.append('')

    # 附录
    md_lines.append('## 附录')
    md_lines.append('')
    md_lines.append('### 千字文简介')
    md_lines.append('')
    md_lines.append('《千字文》与《三字经》、《百家姓》并称为"三百千"，是中国古代的蒙学经典。')
    md_lines.append('')
    md_lines.append('### 作者')
    md_lines.append('')
    md_lines.append('由南北朝时期梁朝散骑侍郎、给事中**周兴嗣**（？—521）奉梁武帝之命编纂。')
    md_lines.append('')
    md_lines.append('### 成书典故')
    md_lines.append('')
    md_lines.append('相传梁武帝命人从王羲之书法中拓取一千个不重复的字，交周兴嗣缀成韵文；周兴嗣一夜成文，鬓发皆白。')
    md_lines.append('')
    md_lines.append('### 特点')
    md_lines.append('')
    md_lines.append('- 全文恰好一千个汉字，无一重复')
    md_lines.append('- 四字一句，两句一韵，对仗工整，文采斐然')
    md_lines.append('- 内容涵盖天文、地理、自然、历史、伦理、教育等诸多方面')
    md_lines.append('- 是"三百千"中成书最早、且唯一确切可知作者与成书年代的一部')
    md_lines.append('')

    return '\n'.join(md_lines)


def main():
    cc = OpenCC('s2t')

    print('正在生成简体版（短语-拼音格式）...')
    simplified_md = generate_markdown(
        PHRASES,
        '千字文',
        '简体版（短语-拼音）',
        '《千字文》是中国古代蒙学经典，由梁朝周兴嗣编纂，相传一千字无一重复，四字成韵。',
        is_traditional=False,
    )
    with open('千字文_简体版.md', 'w', encoding='utf-8') as f:
        f.write(simplified_md)
    print('✅ 简体版已生成: 千字文_简体版.md')

    print('正在生成繁体版（短语-拼音格式）...')
    traditional_md = generate_markdown(
        PHRASES,
        '千字文',
        '繁體版（短語-拼音）',
        '《千字文》是中國古代蒙學經典，由梁朝周興嗣編纂，相傳一千字無一重複，四字成韻。',
        is_traditional=True,
        cc=cc,
    )
    with open('千字文_繁体版.md', 'w', encoding='utf-8') as f:
        f.write(traditional_md)
    print('✅ 繁体版已生成: 千字文_繁体版.md')

    print(f'\n📊 统计信息: 总句数 {len(PHRASES)}，总字数 {len(PHRASES) * 4}')


if __name__ == '__main__':
    main()
