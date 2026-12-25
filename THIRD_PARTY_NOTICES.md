# 第三方内容与许可证说明（Third-Party Notices）

本仓库由**自建脚本、自建文档**与**来自第三方的规范字表、公文扫描件、古典公版文本及少量共享许可文字**共同组成。

根目录 [`LICENSE`](LICENSE)（MIT License）**仅适用于本仓库原创的 Python 脚本与自建说明文档**，不覆盖下表列出的第三方内容、行政公文或已进入公有领域的古典文本。第三方内容依其各自原许可或法律规定使用。

## 一、第三方材料清单

| 项目 | 本仓库位置 | 来源 | 许可 / 法律状态 | 修改与使用说明 | 本地许可证全文 |
| --- | --- | --- | --- | --- | --- |
| 《通用规范汉字表》PDF（国务院公文印制本扫描件，137 页） | `通用规范汉字表/通用规范汉字表.pdf` | 国务院《关于公布〈通用规范汉字表〉的通知》（国发〔2013〕23号）：<https://www.gov.cn/zwgk/2013-08/19/content_2469793.htm>；官方附件：<https://www.gov.cn/gzdt/att/att/site1/20130819/tygfhzb.pdf> | 《著作权法》第 5 条第(1)项行政公文及其通用表格不适用著作权法 | 公文印刷本（2013-06-18 国务院办公厅秘书局印发）原样扫描件，未改动 | 不适用著作权许可 |
| 通用规范汉字表 TSV（8105 行） | `通用规范汉字表/通用规范汉字表_文本.txt` 及其派生的 `通用规范汉字表_完整版.md`、`markdown_output/*.md`、`汉字学习/高频1000字/` 字表基础列 | `lqfeng/ChineseCharacters`：<https://github.com/lqfeng/ChineseCharacters>，文件 `通用规范汉字表(2013)全部(8105字)含拼音、繁体字、异体字.txt` | 上游仓库声明 **Apache-2.0**（无 NOTICE 文件） | 仅将 TSV 文件改名为现名，8105 行内容逐行未改；派生 Markdown 为格式转换（脚本自动生成） | [`LICENSES/Apache-2.0.txt`](LICENSES/Apache-2.0.txt) |
| 甲骨深读摘录（34 篇） | `甲骨文字库/深读精选_34篇.tsv`、`甲骨文字库/深读精选_34篇.md` | 甲骨文·文字文化（oraclebonescript.dev）：<https://oraclebonescript.dev/> | **CC BY-SA 4.0**（原站声明“本站撰写的文字”适用 CC BY-SA 4.0；第三方词典与字体数据不在其内） | 「象形提示」未改动；「深度解读摘要」取自原页简介并删去固定模板尾句。完整署名、原页 URL、许可 URI、修改与先前修改记录见 `深读精选_34篇.md` 头部；须以相同方式共享，不暗示原站背书 | [`LICENSES/CC-BY-SA-4.0.txt`](LICENSES/CC-BY-SA-4.0.txt) |
| 甲骨纯索引指向的原页 URL | `甲骨文字库/` 5 级 TSV、清单与 `全量总索引.tsv` | 同上（`<https://oraclebonescript.dev/...>` 公开 URL 字符串） | 仅索引公开网页链接与汉字、拼音、编号等事实字段；未复制原站 7×38 分类或字形图 | 自建的 5 级分级编排；不复制字形图片/SVG 文件 | 本仓库索引编排为 MIT |
| 康熙部首事实字段（前 1000 字） | `汉字学习/高频1000字/1000字.tsv`（部首列）、`1000字清单.md`、`anki_1000字.txt` 等 | Wikimedia Commons `Commons:Chinese_characters_decomposition`（CCD）页面：<https://commons.wikimedia.org/wiki/Commons:Chinese_characters_decomposition>；经 npm 包 `chinese-characters-decomposition`（<https://www.npmjs.com/package/chinese-characters-decomposition>）整理 | npm 包声明 MIT（仓库无 LICENSE 文件）；Commons 底层表未单独标 MIT（Wikimedia 默认文本为 CC BY-SA 4.0/GFDL，WMF 声明放弃数据库特别权利且事实可自由使用） | 仅提取前 1000 字的康熙部首事实字段（约占 21169 条原表的 4.72%），不含仓颉码与注释文字；按 WMF 署名惯例链接原 Commons 页面 | 事实字段不受著作权限制 |
| 汉字学习方法参考 | `汉字学习/README.md` 等自建学习文档 | 喜爱中文（CLI）《如何学习汉字》：<https://cn.studycli.org/zh-CN/chinese-characters/learn-chinese-characters/> | 原文版权归 CLI 所有；学习方法、思路与公开统计事实不受著作权保护 | 自行表述概述并附原文链接；经核查 ≥8 字连续文字重合率约 1.2%–3.4%（主要为机构名、作者名与 URL）；未复制图片或长篇段落 | 见各文档内链接 |

### 关于 `lqfeng/ChineseCharacters` 上游权利链的补充说明

`lqfeng/ChineseCharacters` 的 README 自述其整理来源包括：中文维基词典 `Appendix:通用规范汉字表`（CC BY-SA 文本）、中文维基文库《通用规范汉字表》（CC BY-SA 文本）、政府公开 PDF 以及 Unicode `L2/19-160` 读音文档。上游以 Apache-2.0 再声明存在上游许可链不完全一致的可能。本仓库采取保守做法：保留其 Apache-2.0 声明与许可证全文；同时由于字表本体属行政公文、繁简异体与读音对应属事实数据，继续保留该 TSV 的实质版权风险较低。

## 二、公有领域文本（不主张现代版权）

- 《三字经》（王应麟等，宋末）、《千字文》（周兴嗣，南朝梁）、《百家姓》（宋代佚名）、《弟子规》（李毓秀，清）正文均已进入公有领域，不受著作权法保护。
- 蒙学文档中的**拼音注音**与 **OpenCC 繁简转换结果**：拼音与繁简对应属事实性转换，注音脚本与格式排版为本仓库自建。
- 唐诗（如王维《画》）等古典诗文属公有领域；个别现代短句中化用古诗字句的，已在正文标注性质。

## 三、运行时外部依赖（未打包进仓库）

以下软件包只在用户本地运行生成脚本时通过 `pip` 安装调用，**其代码未复制进本仓库**，使用各自许可证：

- `pypinyin`（MIT License）：用于生成蒙学拼音注音。
- `opencc` / `opencc-python-reimplemented`（Apache-2.0）：用于简繁转换。

## 四、其他

- 根目录 `.gitignore` 为 Visual Studio 模板，源自 `github/gitignore`（**CC0-1.0** 公共领域贡献声明）。
- 商标与名称：甲骨文·文字文化、方正、Anki、OpenCC、GitHub 等名称仅作来源与工具指示性提及，本仓库未使用其官方 Logo，也不暗示上述主体对本项目有官方背书或认证。

## 五、已移除、当前版本不再分发的第三方数据（历史合规说明）

为降低第三方权利风险，本仓库在 2026-12 版权合规整改中**已从当前文件版本移除**以下内容：

1. 原先取自 `mapull/chinese-dictionary` 的中文「释义」（溯源指向汉典「详细解释」，汉典 `/terms/` 声明其源自王同亿《高级汉语词典》且 CC0 不覆盖第三方权利）及取自 `makemeahanzi` 的英文 `definition`。相关权利归原权利人，本仓库不再分发。
2. 原先取自 `makemeahanzi/dictionary.txt`（**LGPL-3.0+**）的部首、六书、结构（IDS）字段。
3. 源站 oraclebonescript.dev 的 7 大类 38 小类编辑分类体系。
4. 《儿歌300首》中 13 首保护期内现代歌曲歌词及译者版权不明的译配歌词；《上海童谣50首》中童话剧《马兰花》（任德耀，卒 1998）唱段。

> **关于 Git 历史**：2026-12-25 已对全部 18 个提交执行历史重写（纯索引化甲骨旧表并替换含现代歌词的旧童谣版本）并强制推送到 `origin/main`，分支历史已不再引用上述旧文件文本。GitHub 服务器在自动垃圾回收前可能仍缓存无分支引用的旧 commit 对象（凭完整 SHA 直链短暂可达），如需立即清除平台缓存须另行联系 GitHub Support 处理。

## 六、版权与许可反馈渠道

如果任何权利人发现本仓库内容未正确标注许可、超出授权范围或涉及侵权，请在 <https://github.com/cuiwenyuan/Hanzi-Chinese-Characters/issues> 提交 Issue 说明权利依据与涉及文件，我们会在核实后及时更正、补充署名或删除相关内容。
