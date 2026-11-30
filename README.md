# 中文字数统计器（md-wordcount）

> 一句话介绍：一个只用 Python 标准库的命令行小工具，统计文本文件的汉字数、字符数和段落数。

写开题报告、论文的时候经常要回答"这篇正文多少字"，而不同软件的统计口径并不一致。这个小工具给出一个固定、可复现的统计结果。

## 这个项目做什么

| 指标 | 说明 |
| --- | --- |
| 汉字 | 按 Unicode 汉字区间逐字统计 |
| 字符数（不含空白） | 去掉空格、换行、制表符后的长度 |
| 字符数（含空白） | 文件内容的原始长度 |
| 段落 | 以空行分隔的文本块数量 |
| 非空行 / 总行数 | 便于判断稿件结构 |

## 运行环境

- Python 3.8 及以上（使用了 `list[str]` 类型标注，所以不能低于 3.9）
- 不需要 pip 安装任何第三方库，全部使用标准库

先确认本机有 Python：

```bash
python --version
```

Windows 上如果提示找不到 `python`，可以试 `py --version`；两者都没有就先安装：

```powershell
winget install Python.Python.3.12
```

## 怎样运行

```bash
git clone https://github.com/<你的用户名>/md-wordcount.git
cd md-wordcount

# 统计仓库自带的示例文章
python wordcount.py sample/示例文章.md

# 统计你自己的稿子（路径含空格时加引号）
python wordcount.py "D:\论文\开题报告.md"
```

Windows 下如果 `python` 不可用，把命令里的 `python` 换成 `py` 即可。

示例输出：

```text
字数统计 · sample\示例文章.md
──────────────────────────────────
汉字                 235
字符数_不含空白     380
字符数_含空白       433
段落                  11
非空行                17
总行数                28
```

## 项目结构

```text
md-wordcount/
├── wordcount.py            # 主程序：统计逻辑 + 命令行入口
├── sample/
│   └── 示例文章.md          # 用于演示的示例文稿
├── .gitignore
└── README.md
```

## 实现说明

1. **读文件**：`read_text()` 依次尝试 UTF-8 → UTF-8 BOM → GB18030，兼容 Windows 下用记事本另存的文稿。
2. **统计**：汉字按 `[\u3400-\u4dbf\u4e00-\u9fff]` 区间匹配；段落按空行切分。
3. **输出对齐**：用 `unicodedata.east_asian_width()` 计算每个字符串在终端占几列（一个汉字占 2 列），再补空格，避免中文标签把数字列挤歪。

## 已知限制

- 当前直接对原文统计，Markdown 的 `#`、`**`、链接网址也会被算进字符数。
- 只支持 `.md` / `.txt`，`.docx` / `.pdf` 请先另存为文本。

## 更新记录

- **v1.0.0**：完成基础统计（汉字、字符数、段落、行数）和命令行入口。
