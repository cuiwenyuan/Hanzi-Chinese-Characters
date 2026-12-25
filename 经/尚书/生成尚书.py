#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成尚书简体版和繁体版 Markdown 文档（十三经注音读本）

格式约定（遵循本仓库《蒙学读本创作规则》）：
- 采用「短语 + 整句拼音」交替格式，不做逐字注音；每两个短语一行，组间用两个空格分隔。
- 拼音始终按简体短语计算；繁体版仅转换显示汉字（OpenCC s2t），拼音完全不变。
- 正文按标点切分为短语（顿号合并入短语，不保留标点），标题以 `('heading', '...')` 存于 SECTIONS，
  输出为三级 Markdown 标题且不注音；连续正文短语两两成对，遇标题自动结算当前行。
- 多音字、古汉语通假字与 pypinyin 未收录的生僻异体字，全部离线预生成并写入
  `<PKG>_data.py` 的 `PHRASE_PINYIN_OVERRIDES` 整句精确覆盖表；生成时优先查表，其余用 pypinyin。

运行方式：在本目录（或任意目录）运行 `python 生成尚书.py`（需安装 pypinyin 与 opencc-python-reimplemented）。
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

from shangshu_data import SECTIONS, PHRASE_PINYIN_OVERRIDES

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

    title = '尚書' if is_traditional else '尚书'
    version_label = '繁體版（短語-拼音）' if is_traditional else '简体版（短语-拼音）'
    intro_text = '《尚書》又稱《書》《書經》，是中國現存最早的歷史文獻彙編，主要保存商周兩代王室誓、誥、訓、命及虞夏商周政治傳說文本，漢以後尊為經。通行本含五十八篇正文，卷末附《尚書序》（舊題孔安國序）及百篇《書序》。' if is_traditional else '《尚书》又称《书》《书经》，是中国现存最早的历史文献汇编，主要保存商周两代王室誓、诰、训、命及虞夏商周政治传说文本，汉以后尊为经。通行本含五十八篇正文，卷末附《尚书序》（旧题孔安国序）及百篇《书序》。'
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
            f'### 《尚书》版本与数据说明',
            '',
            '本读本收录通行本五十八篇（分虞书 5 篇、夏书 4 篇、商书 17 篇、周书 32 篇）及《尚书序》与百篇《书序》。须特别说明：其中古文二十五篇（如《大禹谟》《五子之歌》《泰誓》等）自宋吴棫、朱熹疑辨至清阎若璩《古文尚书考》以来，被多数学者考定为魏晋间托古续作（俗称「伪古文尚书」），但自唐孔颖达《尚书正义》以来与今文篇目合刻通行，本库为保存完整通行文本予以保留并特此提示。《尚书序》《书序》同属先秦两汉旧籍文献，一并按底本保留。',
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
            f'### 《尚書》版本與數據說明',
            '',
            to_trad('本读本收录通行本五十八篇（分虞书 5 篇、夏书 4 篇、商书 17 篇、周书 32 篇）及《尚书序》与百篇《书序》。须特别说明：其中古文二十五篇（如《大禹谟》《五子之歌》《泰誓》等）自宋吴棫、朱熹疑辨至清阎若璩《古文尚书考》以来，被多数学者考定为魏晋间托古续作（俗称「伪古文尚书」），但自唐孔颖达《尚书正义》以来与今文篇目合刻通行，本库为保存完整通行文本予以保留并特此提示。《尚书序》《书序》同属先秦两汉旧籍文献，一并按底本保留。'),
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

    simp_name = '尚书_简体版.md'
    trad_name = '尚书_繁体版.md'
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
