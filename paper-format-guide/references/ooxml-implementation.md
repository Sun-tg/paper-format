# OOXML 实现映射

## 1. 命名空间与包结构

- 主命名空间：`http://schemas.openxmlformats.org/wordprocessingml/2006/main`（前缀 `w`）。
- 关系命名空间：`http://schemas.openxmlformats.org/officeDocument/2006/relationships`（前缀 `r`）。
- 公式命名空间：`http://schemas.openxmlformats.org/officeDocument/2006/math`（前缀 `m`）。
- 关键部件：`word/document.xml`、`word/styles.xml`、`word/numbering.xml`、`word/settings.xml`、`word/headerN.xml`、`word/footerN.xml`、`word/_rels/document.xml.rels`。
- 修改 XML 时保留根节点全部 `xmlns:*` 声明与 `mc:Ignorable` 属性值，否则 Word 可能报文档损坏。

## 2. 样式定义要点

以下 styleId 仅对这两份模板有效。向其他 .docx 套用时，按样式名新建或映射，不要直接复用数字/短 ID 覆盖原有样式。

### 2.1 Normal（styleId=`a2`，default=1）

```xml
<w:style w:type="paragraph" w:default="1" w:styleId="a2">
  <w:name w:val="Normal"/>
  <w:pPr>
    <w:widowControl w:val="0"/>
    <w:autoSpaceDE w:val="0"/><w:autoSpaceDN w:val="0"/>
    <w:adjustRightInd w:val="0"/><w:snapToGrid w:val="0"/>
    <w:spacing w:line="400" w:lineRule="exact"/>
    <w:ind w:firstLineChars="200" w:firstLine="200"/>
    <w:jc w:val="both"/>
  </w:pPr>
  <w:rPr><w:sz w:val="24"/></w:rPr>
</w:style>
```

文档默认字体在 `docDefaults`：`w:rFonts ascii="Times New Roman" eastAsia="宋体" hAnsi="Times New Roman" cs="Times New Roman"`。

### 2.2 标题样式（`1`、`21`、`31`）

```xml
<!-- heading 1 -->
<w:style w:type="paragraph" w:styleId="1">
  <w:name w:val="heading 1"/><w:basedOn w:val="a2"/><w:next w:val="a2"/>
  <w:pPr>
    <w:numPr><w:ilvl w:val="0"/><w:numId w:val="12"/></w:numPr>
    <w:spacing w:before="240" w:after="120" w:line="240" w:lineRule="auto"/>
    <w:ind w:firstLineChars="0" w:firstLine="0"/>
    <w:outlineLvl w:val="0"/>
  </w:pPr>
  <w:rPr>
    <w:rFonts w:ascii="Times New Roman" w:eastAsia="黑体" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>
    <w:b/><w:bCs/><w:kern w:val="44"/><w:sz w:val="32"/><w:szCs w:val="32"/>
  </w:rPr>
</w:style>
```

- `21`：`ilvl=1`，before=120 after=120，outlineLvl=1，sz=28，kern=28。
- `31`：`ilvl=2`，before=120 after=60，outlineLvl=2，sz=24、szCs=24，无自定义 tabs。
- 三级样式均 `basedOn=a2`，但 `rFonts eastAsia=黑体`、`b`、`bCs` 显式覆盖。

### 2.3 自定义段落样式

| styleId | 名称 | 关键 pPr | 关键 rPr |
|---|---|---|---|
| `frontheading` | 文前标题 | spacing before=240 after=120 line=240 auto；ind firstLineChars=0 firstLine=0；jc=center | rFonts eastAsia=黑体 ascii/hAnsi/cs=Times New Roman；b；bCs；sz=32 |
| `afd` | 图片，代码，表标题 | keepNext；spacing before=60 after=120 line=240 auto；ind 0；jc=center | rFonts eastAsia=宋体 ascii/hAnsi/cs=Times New Roman；sz=18；无 b/bCs |
| `afff1` | caption（图片） | keepNext；spacing before=120 after=60 line=240 auto；ind 0；jc=center | rFonts eastAsia=黑体 ascii/hAnsi/cs=Times New Roman；sz=21 |
| `afff2` | 代码 | keepNext；keepLines；pBdr top/left/bottom/right single sz=4 space=4 color=A6A6A6；shd fill=F2F2F2；spacing before=60 after=120 line=240 auto；ind firstLineChars=0 firstLine=0 | rFonts ascii= Courier New eastAsia=宋体 hAnsi=Courier New cs=Courier New；sz=21；szCs=21 |
| `note` | 图表注释 | spacing before=0 after=120 line=240 auto；ind 0；jc=left | rFonts eastAsia=宋体 ascii/hAnsi/cs=Times New Roman；sz=18；szCs=18 |

`frontheading`、`note`、`afff2` 为新增样式，`w:customStyle="1"`。

Normal 为固定值 20 磅行距（`line=400 exact`）；表内 `ad`、题注 `afd`、图表注释 `note`、代码 `afff2`、页眉页脚等均显式设置单倍行距，不继承固定行距；公式段单独为 1.5 倍行距。正文若插入图片或行内大公式，应为所在段落单独设置 `lineRule="auto"`，避免被固定行距裁切。

### 2.4 其他样式

- `ad`（Normal (Web)）：在原有基础上增加 `spacing line=240 lineRule=auto`，供表内段落继承单倍行距。
- `af5`（header）：`pBdr/bottom single sz=6 space=1 color=auto`；`tabs center=4153 right=8306`；`jc=center`；增加 `spacing line=240 lineRule=auto`；`sz=18`。
- `a7`（footer）：增加 `spacing line=240 lineRule=auto`；`sz=18`。
- `TOC1/TOC2/TOC3`：均增加 `spacing line=240 lineRule=auto`；缩进分别无 / `leftChars=200 left=200` / `leftChars=400 left=400`。
- `a1`（List Paragraph，别名 文献）：`numPr numId=9`；`ind firstLineChars=0 firstLine=0`；`kern=2`；`sz=21 szCs=24`；文档中条目直接 `ind left=442 hanging=442`。

## 3. 编号定义

### 3.1 标题多级列表

`word/numbering.xml` 新增：

```xml
<w:abstractNum w:abstractNumId="11">
  <w:nsid w:val="5A3C7E21"/>
  <w:multiLevelType w:val="hybridMultilevel"/>
  <w:lvl w:ilvl="0">
    <w:start w:val="1"/><w:numFmt w:val="decimal"/>
    <w:pStyle w:val="1"/><w:suff w:val="space"/>
    <w:lvlText w:val="%1"/><w:lvlJc w:val="left"/>
    <w:pPr><w:ind w:left="0" w:firstLine="0"/></w:pPr>
  </w:lvl>
  <w:lvl w:ilvl="1">... pStyle=21 lvlText=%1.%2 ...</w:lvl>
  <w:lvl w:ilvl="2">... pStyle=31 lvlText=%1.%2.%3 ...</w:lvl>
</w:abstractNum>
<w:num w:numId="12"><w:abstractNumId w:val="11"/></w:num>
```

- 正文标题段落删除手打的序号前缀，由编号渲染。
- 毕业论文的参考文献、致谢段落直接设置：

```xml
<w:numPr><w:ilvl w:val="0"/><w:numId w:val="0"/></w:numPr>
```

以覆盖一级标题样式中的 `numId=12`，取消显示“3 参考文献”“4 致谢”。实验报告模板默认无这两节。

### 3.2 参考文献编号

`numId=9` → `abstractNumId=10`，0 级：`numFmt=decimal`，`lvlText=[%1]`，`lvlJc=left`，`ind left=440 hanging=440`。

## 4. 分节与页眉页脚

### 4.1 sectPr 结构

每个 `w:sectPr` 内元素顺序需符合 schema：`headerReference*`、`footerReference*`、`footnotePr`、`endnotePr`、`pgSz`、`pgMar`、`pgNumType`、`cols`、`docGrid`、`titlePg` 等。模板中 `pgMar` 属性：

```xml
<w:pgMar w:top="1418" w:right="1418" w:bottom="1418" w:left="1701"
         w:header="851" w:footer="992" w:gutter="0"/>
```

封面 / 第二题名页保留：

```xml
<w:pgMar w:top="1871" w:right="1474" w:bottom="1361" w:left="1588"
         w:header="1361" w:footer="1247" w:gutter="0"/>
```

### 4.2 英文摘要与目录分节（毕业论文）

实验报告模板不设英文摘要节、参考文献节与致谢节，共 4 节（封面、中文摘要、目录、正文）；正文节 `sectPr` 位于 body 末尾，目录只保留章节条目。

毕业论文模板按以下方式拆分英文摘要与目录：

- 英文摘要段（文字以 `Keywords:` 开头的段落）：
  - 删除段落中原有的 `<w:br w:type="page"/>`；
  - 在其 `w:pPr` 末尾（`sectPr` 顺序位）插入新建 `w:sectPr`：复制原英文+目录节 sectPr，移除 `titlePg` 与全部 `headerReference`/`footerReference`，仅保留：
    - `headerReference type="default" r:id="header6"`（Abstract）
    - `footerReference type="default" r:id="footer5|footer6"`（所属模板的 PAGE 页脚）
    - 原 `pgSz`、`pgMar`、`pgNumType fmt="lowerRoman"`、`cols`、`docGrid`。
- 目录末尾保留原 `sectPr`，移除 `first` 页眉/页脚引用与 `titlePg`，默认页眉指向“目录”页眉部件（`header5.xml`），默认页脚指向 PAGE 页脚部件。
- 分节后节数：实验报告 4、毕业论文 8。

### 4.3 模板页眉页脚部件对应

实验报告：

| 节 | 默认页眉 | 默认页脚 |
|---|---|---|
| 1 封面 | 空（header2） | 空（footer2） |
| 2 中文摘要 | header4（摘要） | footer4（PAGE） |
| 3 目录 | header5（目录） | footer5（PAGE） |
| 4 正文 | header7（【实验题目占位符】实验报告） | footer7（PAGE） |

毕业论文：

| 节 | 默认页眉 | 默认页脚 |
|---|---|---|
| 1 封面 | header2（空） | footer2（空） |
| 2 第二题名页 | 无 | footer4（空） |
| 3 中文摘要 | header4（摘要） | footer5（PAGE） |
| 4 英文摘要 | header6（Abstract） | footer6（PAGE） |
| 5 目录 | header5（目录） | footer6（PAGE） |
| 6 正文 | header7（内蒙古大学毕业论文） | footer8（PAGE） |
| 7–8 | 无引用，继承第 6 节 | 无引用，继承第 6 节 |

实际 `rId` 以 `word/_rels/document.xml.rels` 为准；分节操作需读取原节的 `w:headerReference w:type="first"` 与 `w:footerReference w:type="default"` 的 `r:id`，不要硬编码。

## 5. 段落与文本级实现

### 5.1 前置标题

- 摘要页题目、“摘 要”、“目录”段落：`pStyle=frontheading`；删除段落直接 `spacing`、`ind`、`jc` 与 `pPr/rPr`；删除各 run 的直接 `rPr`，让样式控制字体字号。
- “目录”段落不得保留原 `pStyle=1`。
- 毕业论文的“参考文献”“致谢”：保留 `pStyle=1`、直接 `jc=center`；删除直接 `spacing`；插入直接 `numPr`（numId=0）。

### 5.2 标题去手打序号

对 `pStyle` 属于 `1`、`21`、`31` 的正文段落，找到第一个 `w:t`，删除匹配 `^\s*\d+(?:\.\d+)*\s+` 的前缀。目录条目（TOC 域缓存）不改。

### 5.3 引用上标

仅毕业论文模板使用文献引用上标；实验报告模板已删除正文占位中的“相关研究可引用参考文献”分句与对应上标 run。

对文本严格匹配 `^\[\d+\]$` 的单文献引用 run，在其 `w:rPr` 中加入：

```xml
<w:vertAlign w:val="superscript"/>
```

`w:vertAlign` 位于 `w:rPr` 顺序中 `w:szCs`/`w:highlight` 之后、`w:rtl` 之前。

每个引用位置只允许一个上标文献编号；不得使用 `[1-3]`、`[1,2]` 等多文献写法。正文引用编号按出现顺序应递增；乱序时重排文末参考文献列表并重新编号，不修改正文内容与引用位置。

### 5.4 关键词标签加粗

段落文字以“关键词：”或“Keywords:”开头时，将首个 run 拆成两个：
- 新 run 文本为标签本身，克隆原 `rPr` 并加 `<w:b/>`、`<w:bCs/>`；
- 原 run 文本保留标签之后的内容；英文保留前导空格并加 `xml:space="preserve"`。

### 5.5 公式段落

```xml
<w:pPr>
  <w:tabs>
    <w:tab w:val="center" w:pos="4394"/>
    <w:tab w:val="right" w:pos="8787"/>
  </w:tabs>
  <w:spacing w:before="120" w:after="120" w:line="360" w:lineRule="auto"/>
  <w:ind w:firstLineChars="0" w:firstLine="0"/>
</w:pPr>
```

段落内容：`<w:r><w:tab/></w:r>`，`m:oMath`，`<w:r><w:tab/></w:r>`，编号 run“（1-1）”。

### 5.6 代码段落

- 段落仅保留 `<w:pStyle w:val="afff2"/>`；删除直接 `w:ind`、直接 `w:pBdr`。
- run 中删除直接 `w:rFonts`（尤其 `w:hint="eastAsia"`），字体完全继承 `afff2`。
- 代码标题段落 `pStyle=afd`，删除其直接 `pBdr`。
- 分页属性：`afff2` 带 `keepNext` 与 `keepLines`，`afd` 带 `keepNext`；所有代码块无论行数都依靠样式继承保持整块同页并防止段内被切开，不得在代码行直接加入 `<w:keepNext w:val="0"/>`，也不得删除 `keepLines`；代码块两侧出现空白时通过增删或调整代码前后的正文消除。
- 代码段内不得出现 `<w:br/>`：每行代码独立成段，新增代码行复制原代码段而非在段内插入软换行。
- 代码块最后一行之后不得直接是下一章标题，应补齐代码说明或过渡正文。
- 表格不加整表同页：不得为消除空白在单元格段落加 `keepNext`；跨页由 `tblHeader` 重复表头、`cantSplit` 防止行内拆分。
- 用 LibreOffice/Word 转 PDF 核对：某页顶部只剩代码尾部且代码框无上边框，或单个代码段被页边界从中间切开，说明存在未套用 `afff2` 的手动代码段落、`keepNext`/`keepLines` 被直接关闭或段内存在 `<w:br/>` 软换行，需清理直接覆盖并按每行独立段落拆分；某页只有完整代码块且下方大片空白，保持代码整块同页，通过增删或调整代码前后的正文、代码说明消除空白。

### 5.7 图注 / 表注

文字以“【图注占位】”或“【表注占位】”开头的段落：
- `pStyle=note`；
- 删除直接 `w:ind`。

### 5.8 封面空白段

位于前 `cover_count` 节（实验报告 1，毕业论文 2）内、既无 `pStyle` 也无 `spacing` 的段落，插入：

```xml
<w:spacing w:line="400" w:lineRule="exact"/>
```

### 5.8b 列表与分点

- 禁止圆点项目符号列表：正文段落不得出现 `w:numPr` 指向 `numFmt=bullet` 的编号（`numId=1/2/5/8/11` 等），不得使用 `pStyle` 为 `a0`、`20`、`30`、`40`、`50` 的 List Bullet 样式，也不得在段首手打“•”“·”“●”。标题的多级自动编号（`numId=12`）与参考文献编号（`numId=9`，`numFmt=decimal`）不受此限。
- 改用编号段落：`pStyle` 为 `a2` 或省略，直接设置 `w:ind w:firstLine="480"`，段首文字写“（1）”“（2）”；编号为普通文本，不设 `numPr`。

### 5.9 正文引用占位段落

在每个图表公式代码对象前插入普通正文段落，示例（以图 1-2 为例）：

```xml
<w:p>
  <w:pPr><w:ind w:firstLine="480"/></w:pPr>
  <w:r><w:rPr><w:rFonts w:hint="eastAsia"/></w:rPr><w:t>【正文引用占位】请在此处引用图1-2。</w:t></w:r>
</w:p>
```

- 定位对象：图片段落 `pStyle=afff1`；表题段落 `pStyle=afd` 且文字匹配 `^表`；公式段落含 `m:oMath` 且文字含 `（章-序）`；代码题段落 `pStyle=afd` 且文字匹配 `^代码`。
- 插入位置：对象段落的紧邻前一个兄弟节点（`parent.insertBefore(newP, objectP)`）。
- 文字模板：图 `图{章}-{序}`、表 `表{章}-{序}`、式 `式（{章}-{序}）`、代码 `代码{章}-{序}`。
- 每份模板共 32 段（8 图 + 8 表 + 8 公式 + 8 代码）。实验报告已删除参考文献与致谢后，正文引用占位数量保持不变。

## 6. 表格 XML 要点

```xml
<w:tblPr>
  <w:tblStyle w:val="aff2"/>
  <w:tblW w:w="8787" w:type="dxa"/>
  <w:tblBorders>
    <w:left w:val="none" w:sz="0" .../>
    <w:right w:val="none" .../>
    <w:insideH w:val="none" .../>
    <w:insideV w:val="none" .../>
  </w:tblBorders>
  <w:tblLayout w:type="fixed"/>
  <w:tblLook .../>
</w:tblPr>
<w:tblGrid>
  <w:gridCol w:w="940"/><w:gridCol w:w="1974"/>
  <w:gridCol w:w="2914"/><w:gridCol w:w="2959"/>
</w:tblGrid>
```

- 旧列宽 1000/2100/3100/3150（合计 9350）按新版心缩放为 940/1974/2914/2959（合计 8787）；`w:tcW` 同步替换。
- 首行 `trPr`：

```xml
<w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>
```

- 其余行 `trPr` 仅有 `<w:cantSplit/>`。
- 单元格段落不加入 `<w:keepNext/>`，表格允许跨页；表题 `afd` 的 `keepNext` 只使表题与表格首行同页。
- 表格内全部 `w:sz`、`w:szCs` 设为 `21`。
- 单元格边框保持原三线表设置：首行顶线 sz=12、首行底线 sz=4、末行底线 sz=12，其余无。

## 7. settings.xml

在 `w:compat` 前插入：

```xml
<w:updateFields w:val="true"/>
```

## 8. 目录条目清理

对 `pStyle` 为 `TOC1/2/3` 的段落，删除 run 的 `w:rPr/w:rStyle[@w:val="aff3"]`，去掉蓝色下划线链接样式；将条目段落 `w:pPr/w:tabs/w:tab[@w:val="right"]` 的 `w:pos` 设为 8787。

## 9. 操作与校验建议

- 直接操作 OOXML 时使用保留命名空间前缀的解析方式（如 Python `xml.dom.minidom` 或 lxml），避免 ElementTree 重写命名空间前缀导致 `mc:Ignorable` 失效。
- 重打包 zip 时保留全部原条目（媒体、页眉页脚、rels、docProps），只替换 `document.xml`、`styles.xml`、`numbering.xml`、`settings.xml`。
- 修改后至少验证：`zipfile.testzip() is None`、四个部件均为合法 XML、段落文本无丢失、`python3 scripts/check_format.py` 全部通过。
- 视觉核对可调用 LibreOffice：`soffice --headless --convert-to pdf --outdir <dir> <docx>`；字体缺失时可临时用 fontconfig 将宋体/黑体映射到 Songti SC / Heiti SC，仅用于预览，不改文档。
