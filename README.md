# 格式模板项目

本项目维护内蒙古大学实验报告与毕业论文的 Word 版式模板，并提供配套的格式规范 Skill `paper-format-guide`。

## 目录结构

```text
格式模板/
├── README.md                              项目说明与使用命令
├── 实验报告格式模板（精简版）.docx          实验报告基准模板（版式基准，内容仅为占位）
├── 毕业论文格式模板（精简版）.docx          毕业论文基准模板（版式基准，内容仅为占位）
├── 图源文件/                              两份模板所用插图的 draw.io 源文件与 PDF、PNG 导出图
│   ├── 图1-1_阶段流程图.drawio / .pdf / .png
│   ├── 图1-2_层级结构图.drawio / .pdf / .png
│   ├── 图1-3_趋势折线图.drawio / .pdf / .png
│   ├── 图1-4_横向柱状图.drawio / .pdf / .png
│   ├── 图2-1_实验总体流程示意图.drawio / .pdf / .png
│   ├── 图2-1_系统总体框架示意图.drawio / .pdf / .png
│   ├── 图2-2_实验组与对照组测试结果对比图.drawio / .pdf / .png
│   ├── 图2-2_系统性能测试结果对比图.drawio / .pdf / .png
│   ├── 图2-3_模块关系图.drawio / .pdf / .png
│   └── 图2-4_堆叠柱状图.drawio / .pdf / .png
└── paper-format-guide/                    Word 版式规范 Skill
    ├── SKILL.md                           技能入口：适用条件、版式规则、工作流程与内容边界
    ├── references/
    │   ├── format-spec.md                 全部文档元素的版式参数规范
    │   └── ooxml-implementation.md        样式 ID、分节、编号、页眉页脚等 OOXML 实现映射
    ├── scripts/
    │   ├── check_format.py                校验 .docx 是否符合模板版式规范
    │   └── sync_templates.py              同步或检查根目录模板与 Skill 模板副本
    └── assets/
        └── templates/                     Skill 随附的两份模板副本
            ├── 实验报告格式模板（精简版）.docx
            └── 毕业论文格式模板（精简版）.docx
```

## 环境要求

- Python 3.9 或更高版本，只使用标准库，无需安装第三方依赖。
- 查看与编辑 `.docx` 需要 Microsoft Word 或 WPS。
- 可选的 PDF 预览转换需要 LibreOffice（`soffice` 命令）。

## 安装

项目本身无需安装依赖。需要作为 WorkBuddy 项目级 Skill 使用时执行：

```bash
cd "/Users/joe/Desktop/2_github_pro/格式模板"
mkdir -p .workbuddy/skills
cp -R paper-format-guide .workbuddy/skills/
```

安装到用户级技能目录：

```bash
mkdir -p ~/.workbuddy/skills
cp -R "/Users/joe/Desktop/2_github_pro/格式模板/paper-format-guide" ~/.workbuddy/skills/
```

## 使用

校验模板格式：

```bash
cd "/Users/joe/Desktop/2_github_pro/格式模板/paper-format-guide"
python3 scripts/check_format.py "../实验报告格式模板（精简版）.docx" --kind report
python3 scripts/check_format.py "../毕业论文格式模板（精简版）.docx" --kind thesis
```

同步根目录模板到 Skill 副本：

```bash
cd "/Users/joe/Desktop/2_github_pro/格式模板/paper-format-guide"
python3 scripts/sync_templates.py
```

仅检查是否同步：

```bash
cd "/Users/joe/Desktop/2_github_pro/格式模板/paper-format-guide"
python3 scripts/sync_templates.py --check
```

LibreOffice 转 PDF 预览：

```bash
cd "/Users/joe/Desktop/2_github_pro/格式模板"
mkdir -p /tmp/format-preview
soffice --headless --convert-to pdf --outdir /tmp/format-preview "实验报告格式模板（精简版）.docx" "毕业论文格式模板（精简版）.docx"
```

## 配置项

| 名称 | 必填 | 默认值 | 说明 |
|---|---|---|---|
| `check_format.py --kind` | 是 | 无 | 文档类型：`report` 为实验报告，`thesis` 为毕业论文 |
| `sync_templates.py --source-dir` | 否 | 脚本所在 Skill 目录的上一级（即项目根目录） | 根目录模板所在目录 |
| `sync_templates.py --check` | 否 | 未指定时执行同步复制 | 只检查根目录模板与 Skill 副本是否一致，不写入文件 |
| `paper-format-guide` 安装路径 | 否 | 项目根目录 `paper-format-guide/` | 复制到 `.workbuddy/skills/` 或 `~/.workbuddy/skills/` 后生效 |
