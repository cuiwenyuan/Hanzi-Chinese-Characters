#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成礼记简体版和繁体版 Markdown 文档（十三经注音读本）

格式约定（遵循本仓库《蒙学读本创作规则》）：
- 采用「短语 + 整句拼音」交替格式，不做逐字注音；每两个短语一行，组间用两个空格分隔。
- 拼音始终按简体短语计算；繁体版仅转换显示汉字（OpenCC s2t），拼音完全不变。
- 正文按标点切分为短语（顿号合并入短语，不保留标点），标题以 `('heading', '...')` 存于 SECTIONS，
  输出为三级 Markdown 标题且不注音；连续正文短语两两成对，遇标题自动结算当前行。
- 多音字、古汉语通假字与 pypinyin 未收录的生僻异体字，全部离线预生成并写入
  `<PKG>_data.py` 的 `PHRASE_PINYIN_OVERRIDES` 整句精确覆盖表；生成时优先查表，其余用 pypinyin。

运行方式：在本目录（或任意目录）运行 `python 生成礼记.py`（需安装 pypinyin 与 opencc-python-reimplemented）。
"""

import os
import re
import sys
from functools import lru_cache

from pypinyin import pinyin, Style
from opencc import OpenCC

BASE = os.path.dirname(os.path.abspath(__file__))
if BASE not in sys.path:
    sys.path.insert(0, BASE)

from liji_data import SECTIONS, PHRASE_PINYIN_OVERRIDES

VALID_SYLL_RE = re.compile(r'^[a-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜêü]+$')


@lru_cache(maxsize=None)
def group_pinyin(phrase):
    """取得一个简体短语的整句拼音（带声调，优先整句覆盖表；标本调）。"""
    if phrase in PHRASE_PINYIN_OVERRIDES:
        return PHRASE_PINYIN_OVERRIDES[phrase]
    raw = pinyin(phrase, style=Style.TONE, heteronym=False)
    syllables = []
    for i, (ch, item) in enumerate(zip(phrase, raw)):
        s = item[0]
        # 古汉语读本统一标本调与固定正音：一/不标本调；子、卜、裳、得在古汉语中不作轻声；
        # 「没」古汉语读 mò（死/终/淹没，不读现代轻声白读的 méi），「俟」除复姓万俟外读 sì（等待）
        if ch == '一' and s in ('yī', 'yí', 'yǐ', 'yì'):
            s = 'yī'
        elif ch == '不' and s in ('bù', 'bú'):
            s = 'bù'
        elif ch == '子' and s == 'zi':
            s = 'zǐ'
        elif ch == '卜' and s == 'bo':
            s = 'bǔ'
        elif ch == '裳' and s == 'shang':
            s = 'cháng'
        elif ch == '得' and s == 'de':
            s = 'dé'
        elif ch == '没' and s == 'méi':
            s = 'mò'
        elif ch == '俟' and s == 'qí' and (i == 0 or phrase[i - 1] != '万'):
            s = 'sì'
        syllables.append(s)
    result = ' '.join(syllables)
    return result


def body_phrases():
    """返回全部正文短语（不含标题）。"""
    out = []
    for _, _, items in SECTIONS:
        for it in items:
            if isinstance(it, str):
                out.append(it)
    return out


def validate_data():
    """校验覆盖表：键必须出现在正文，音节数必须等于短语字数且为合法拼音音节。"""
    phrases = set(body_phrases())
    for key, val in PHRASE_PINYIN_OVERRIDES.items():
        if key not in phrases:
            raise ValueError(f'覆盖表键不在正文短语中: {key!r}')
        syls = val.split()
        if len(syls) != len(key):
            raise ValueError(f'覆盖表音节数与字数不一致: {key!r} -> {val!r}')
        for s in syls:
            if not VALID_SYLL_RE.match(s):
                raise ValueError(f'非法拼音音节: {key!r} -> {s!r}')
    # 全量正文注音合法性自检（不输出原文之外的字符）
    for p in phrases:
        syls = group_pinyin(p).split()
        if len(syls) != len(p):
            raise ValueError(f'短语拼音音节数不一致: {p!r} -> {group_pinyin(p)!r}')
        for s in syls:
            if not VALID_SYLL_RE.match(s):
                raise ValueError(f'短语出现未注音汉字: {p!r} -> {s!r}')


def build_pair_line(groups_with_pinyin):
    """将 1–2 个 (显示汉字, 拼音) 拼接为一行：短语 拼音  短语 拼音。"""
    return '  '.join(f'{g} {pin}' for g, pin in groups_with_pinyin)


def stats():
    ps = body_phrases()
    n_head = sum(1 for _, _, items in SECTIONS for it in items if not isinstance(it, str))
    n_chars = sum(len(p) for p in ps)
    return len(SECTIONS), n_head, len(ps), n_chars


def generate_markdown(is_traditional=False, cc=None):
    """生成 Markdown。拼音始终按简体短语计算，繁体版仅转换显示文字。"""
    def to_trad(s):
        return cc.convert(s).replace('衆', '眾') if cc else s

    title = '禮記' if is_traditional else '礼记'
    version_label = '繁體版（短語-拼音）' if is_traditional else '简体版（短语-拼音）'
    intro_text = '《禮記》又稱《小戴禮記》，共四十九篇，傳為西漢戴聖編纂，實為戰國至漢初儒家禮學論文、禮制解釋與孔子及弟子言行故事的彙編。其中《大學》《中庸》《禮運》《樂記》《學記》《檀弓》等篇對中國思想史、教育史與禮制史影響至深。' if is_traditional else '《礼记》又称《小戴礼记》，共四十九篇，传为西汉戴圣编纂，实为战国至汉初儒家礼学论文、礼制解释与孔子及弟子言行故事的汇编。其中《大学》《中庸》《礼运》《乐记》《学记》《檀弓》等篇对中国思想史、教育史与礼制史影响至深。'
    n_sec, n_head, n_phr, n_char = stats()

    md_lines = [
        f'# {title}',
        '',
        f'> **{version_label}**',
        '',
        to_trad(intro_text) if is_traditional else intro_text,
        '',
        f'**全书共 {n_sec} 个板块、{n_head} 个标题（不注音）、{n_phr} 个正文短语，正文汉字共 {n_char} 字**'
        if not is_traditional else
        f'**全書共 {n_sec} 個板塊、{n_head} 個標題（不注音）、{n_phr} 個正文短語，正文漢字共 {n_char} 字**',
        '',
        '格式说明：正文按标点切分为短语（顿号合并入短语，不保留标点），每个短语后紧跟整句带调拼音，每两个短语一行、组间空两格；'
        '篇名、卦名、年份等标题以三级标题列出不注音，遇标题自动换行结算，跨标题不强行配对。拼音一律按简体短语计算，繁体版只转换汉字。'
        if not is_traditional else
        '格式說明：正文按標點切分為短語（頓號合併入短語，不保留標點），每個短語後緊跟整句帶調拼音，每兩個短語一行、組間空兩格；'
        '篇名、卦名、年份等標題以三級標題列出不注音，遇標題自動換行結算，跨標題不強行配對。拼音一律按簡體短語計算，繁體版只轉換漢字。',
        '',
        '---',
        '',
    ]

    for sec_name, sec_desc, items in SECTIONS:
        disp_name = to_trad(sec_name) if is_traditional else sec_name
        disp_desc = to_trad(sec_desc) if is_traditional else sec_desc
        md_lines.append(f'## {disp_name}')
        md_lines.append('')
        if disp_desc:
            md_lines.append(f'*{disp_desc}*')
            md_lines.append('')

        pending = []

        def flush_pending():
            nonlocal pending
            if pending:
                md_lines.append(build_pair_line(pending))
                md_lines.append('')
                pending = []

        for it in items:
            if isinstance(it, tuple) and it[0] == 'heading':
                flush_pending()
                htext = it[1]
                md_lines.append(f"### {to_trad(htext) if is_traditional else htext}")
                md_lines.append('')
            else:
                p = it
                pin = group_pinyin(p)  # 始终按简体短语计算
                disp = to_trad(p) if is_traditional else p
                pending.append((disp, pin))
                if len(pending) == 2:
                    flush_pending()
        flush_pending()
        md_lines.extend(['---', ''])

    # 附录
    if not is_traditional:
        appendix = [
            '## 附录',
            '',
            f'### 《礼记》版本与数据说明',
            '',
            '按通行小戴《礼记》四十九篇分节。底本《投壶》篇中的圆圈、方格、半圈等鼓谱击鼓符号已剔除，并完整保留鼓谱口令文字（如「取半以下为投壶礼」中的「半」字经专门保护处理，不被误删）。底本个别异体/讹字（如《缁衣》相关引文中作「䌶衣」者按通行本「缁衣」之义注音 zī）在校核与数据说明中单独记录。',
            '',
            '### 阅读与校验提示',
            '',
            '- 注音由 `pypinyin` 按短语生成，并经 `PHRASE_PINYIN_OVERRIDES` 校正多音字、通假字与生僻异体字；个别古字异读存争议处已在 README 说明。',
            '- 拼音标本调（「一」「不」不按口语变调标写），「子」「卜」「裳」等古汉语常用字不标轻声。',
            '- 如需了解底本来源、清洗规则、交叉校核结果与版权边界，请阅读本目录下的 [README](README.md)。',
            '',
        ]
    else:
        appendix = [
            '## 附錄',
            '',
            f'### 《禮記》版本與數據說明',
            '',
            to_trad('按通行小戴《礼记》四十九篇分节。底本《投壶》篇中的圆圈、方格、半圈等鼓谱击鼓符号已剔除，并完整保留鼓谱口令文字（如「取半以下为投壶礼」中的「半」字经专门保护处理，不被误删）。底本个别异体/讹字（如《缁衣》相关引文中作「䌶衣」者按通行本「缁衣」之义注音 zī）在校核与数据说明中单独记录。'),
            '',
            '### 閱讀與校驗提示',
            '',
            '- 注音由 `pypinyin` 按短語生成，並經 `PHRASE_PINYIN_OVERRIDES` 校正多音字、通假字與生僻異體字；個別古字異讀存爭議處已在 README 說明。',
            '- 拼音標本調（「一」「不」不按口語變調標寫），「子」「卜」「裳」等古漢語常用字不標輕聲。',
            '- 如需了解底本來源、清洗規則、交叉校核結果與版權邊界，請閱讀本目錄下的 [README](README.md)。',
            '',
        ]
    md_lines.extend(appendix)
    return '\n'.join(md_lines)


def main():
    os.chdir(BASE)
    validate_data()
    cc = OpenCC('s2t')

    simp_name = '礼记_简体版.md'
    trad_name = '礼记_繁体版.md'
    print('正在校验并生成简体版（短语-拼音格式）...')
    with open(simp_name, 'w', encoding='utf-8', newline='\n') as f:
        f.write(generate_markdown(is_traditional=False))
    print(f'简体版已生成: {simp_name}')

    print('正在生成繁体版（短语-拼音格式）...')
    with open(trad_name, 'w', encoding='utf-8', newline='\n') as f:
        f.write(generate_markdown(is_traditional=True, cc=cc))
    print(f'繁体版已生成: {trad_name}')

    n_sec, n_head, n_phr, n_char = stats()
    print(f'统计信息: {n_sec} 个板块, {n_head} 个标题, {n_phr} 个正文短语, {n_char} 个汉字, {len(PHRASE_PINYIN_OVERRIDES)} 条覆盖')


if __name__ == '__main__':
    main()
