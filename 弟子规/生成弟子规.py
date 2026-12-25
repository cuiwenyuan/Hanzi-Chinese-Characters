#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成弟子规简体版和繁体版 Markdown 文档
格式参考三字经/百家姓/千字文：每 3 字为一组（短语），其后紧跟整组拼音；每两组为一行，空格分隔。
例：弟子规 dì zǐ guī  圣人训 shèng rén xùn
"""

from pypinyin import pinyin, Style
from opencc import OpenCC
from dizigui_data import SECTIONS, PHRASES, PHRASE_PINYIN_OVERRIDES


def group_pinyin(phrase):
    """取得一个 3 字短语的拼音（带声调，优先使用整句特殊读音覆盖）"""
    if phrase in PHRASE_PINYIN_OVERRIDES:
        return PHRASE_PINYIN_OVERRIDES[phrase]
    return ' '.join(pinyin(ch, style=Style.TONE, heteronym=False)[0][0] for ch in phrase)


def build_pair_line(groups_with_pinyin):
    """将一组(2个) (短语, 拼音) 拼接为一行：短语 拼音  短语 拼音"""
    return '  '.join(f'{g} {pin}' for g, pin in groups_with_pinyin)


def generate_markdown(is_traditional=False, cc=None):
    """生成弟子规 markdown（短语-拼音格式）
    拼音始终按简体短语计算；繁体版仅转换显示文字，确保读音一致。"""
    def to_trad(s):
        return cc.convert(s).replace('衆', '眾') if cc else s

    title = '弟子規' if is_traditional else '弟子规'
    version_label = '繁體版（短語-拼音）' if is_traditional else '简体版（短语-拼音）'
    intro_text = (
        '《弟子規》原名《訓蒙文》，清朝秀才李毓秀所作，全文一千零八十字，'
        '列述在家、出外、待人、接物與學習上應恪守的守則規範。'
        if is_traditional else
        '《弟子规》原名《训蒙文》，清朝秀才李毓秀所作，全文1080字，'
        '列述在家、出外、待人、接物与学习上应该恪守的守则规范。'
    )
    desc_line = (
        '全文三字一句，兩句一韻，集中國傳統家訓、家規、家教之大成，'
        '被譽為「開蒙養正之最上乘者」。'
        if is_traditional else
        '全文三字一句，两句一韵，集中国传统家训、家规、家教之大成，'
        '被誉为「开蒙养正之最上乘者」。'
    )

    md_lines = []
    md_lines.append(f'# {title}')
    md_lines.append('')
    md_lines.append(f'> **{version_label}**')
    md_lines.append('')
    md_lines.append(intro_text)
    md_lines.append('')
    md_lines.append(desc_line)
    md_lines.append('')
    md_lines.append(f'**全文共 {len(PHRASES)} 句，{len(PHRASES) * 3} 字**')
    md_lines.append('')
    md_lines.append(
        '格式说明：每个三字短语作为一个整体，其后紧跟该句拼音，再接下一短语；每两句为一组排成一行。'
        if not is_traditional else
        '格式說明：每個三字短語作為一個整體，其後緊跟該句拼音，再接下一短語；每兩句為一組排成一行。'
    )
    md_lines.append('')
    md_lines.append('---')
    md_lines.append('')

    # 分篇（总叙 + 七章）
    for idx, (section_name, section_desc, sec_phrases) in enumerate(SECTIONS, 1):
        disp_name = to_trad(section_name) if is_traditional else section_name
        disp_desc = to_trad(section_desc) if is_traditional else section_desc
        md_lines.append(f'## {disp_name}')
        md_lines.append('')
        md_lines.append(f'*{disp_desc}*')
        md_lines.append('')

        # 每2句一组，一组一行
        for j in range(0, len(sec_phrases), 2):
            pair = sec_phrases[j:j + 2]
            groups = []
            for p in pair:
                disp = to_trad(p) if is_traditional else p
                groups.append((disp, group_pinyin(p)))
            md_lines.append(build_pair_line(groups))
            md_lines.append('')

        md_lines.append('---')
        md_lines.append('')

    # 附录
    appendix = [
        ('附录', '附錄'),
        ('### 弟子规简介', '### 弟子規簡介'),
        ('《弟子规》原名《训蒙文》，与《三字经》《百家姓》《千字文》同为中国传统蒙学经典，'
         '有「人生第一步，天下第一规」之称。',
         '《弟子規》原名《訓蒙文》，與《三字經》《百家姓》《千字文》同為中國傳統蒙學經典，'
         '有「人生第一步，天下第一規」之稱。'),
        ('### 作者与修订', '### 作者與修訂'),
        ('由清朝康熙年间秀才**李毓秀**（1662—1722）所作，后经清朝**贾存仁**修订改编，'
         '并更名为《弟子规》。',
         '由清朝康熙年間秀才**李毓秀**（1662—1722）所作，後經清朝**賈存仁**修訂改編，'
         '並更名為《弟子規》。'),
        ('### 成书依据', '### 成書依據'),
        ('以《论语·学而》「弟子入则孝，出则弟，谨而信，泛爱众，而亲仁，行有余力，则以学文」'
         '为纲领，分篇演述，具体列举为人子弟在家、出外、待人接物、求学应有的礼仪与规范。',
         '以《論語·學而》「弟子入則孝，出則弟，謹而信，泛愛眾，而親仁，行有餘力，則以學文」'
         '為綱領，分篇演述，具體列舉為人子弟在家、出外、待人接物、求學應有的禮儀與規範。'),
        ('### 价值', '### 價值'),
        ('- 集中国传统家训、家规、家教之大成，被誉为「开蒙养正之最上乘者」\n'
         '- 影响之广，读诵之盛，仅次于《三字经》\n'
         '- 语言浅显易懂、朗朗上口，注重将道德认知落实于日常行为规范\n'
         '- 至今仍是儿童启蒙教育与家风建设的重要读本',
         '- 集中國傳統家訓、家規、家教之大成，被譽為「開蒙養正之最上乘者」\n'
         '- 影響之廣，讀誦之盛，僅次於《三字經》\n'
         '- 語言淺顯易懂、朗朗上口，注重將道德認知落實於日常行為規範\n'
         '- 至今仍是兒童啟蒙教育與家風建設的重要讀本'),
        ('### 主要内容', '### 主要內容'),
        ('1. **总叙**：点明全书纲领，出自《论语·学而》\n'
         '2. **入则孝**：居家侍奉父母、敬亲顺亲的规矩\n'
         '3. **出则弟**：外出敬重兄长、尊崇长者的礼节\n'
         '4. **谨**：起居、仪容、饮食、行事的谨慎规范\n'
         '5. **信**：言语诚信、谨慎许诺、见贤思齐的准则\n'
         '6. **泛爱众**：待人仁爱宽厚、推己及人的规范\n'
         '7. **亲仁**：亲近仁德之士、远避小人\n'
         '8. **余力学文**：力行之后余力学文、读书治学的方法',
         '1. **總敘**：點明全書綱領，出自《論語·學而》\n'
         '2. **入則孝**：居家侍奉父母、敬親順親的規矩\n'
         '3. **出則弟**：外出敬重兄長、尊崇長者的禮節\n'
         '4. **謹**：起居、儀容、飲食、行事的謹慎規範\n'
         '5. **信**：言語誠信、謹慎許諾、見賢思齊的準則\n'
         '6. **泛愛眾**：待人仁愛寬厚、推己及人的規範\n'
         '7. **親仁**：親近仁德之士、遠避小人\n'
         '8. **餘力學文**：力行之後餘力學文、讀書治學的方法'),
    ]
    for simp, trad in appendix:
        md_lines.append(trad if is_traditional else simp)
        md_lines.append('')

    return '\n'.join(md_lines)


def main():
    cc = OpenCC('s2t')

    print('正在生成简体版（短语-拼音格式）...')
    simplified_md = generate_markdown(is_traditional=False)
    with open('弟子规_简体版.md', 'w', encoding='utf-8') as f:
        f.write(simplified_md)
    print('✅ 简体版已生成: 弟子规_简体版.md')

    print('正在生成繁体版（短语-拼音格式）...')
    traditional_md = generate_markdown(is_traditional=True, cc=cc)
    with open('弟子规_繁体版.md', 'w', encoding='utf-8') as f:
        f.write(traditional_md)
    print('✅ 繁体版已生成: 弟子规_繁体版.md')

    print(f'\n📊 统计信息: 总句数 {len(PHRASES)}，总字数 {len(PHRASES) * 3}，分 {len(SECTIONS)} 篇')


if __name__ == '__main__':
    main()
