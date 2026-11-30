# 中文字数统计器（md-wordcount）

> 一句话介绍：一个只用 Python 标准库的命令行小工具，把 Markdown 里"看不见的格式标记"去掉之后再统计汉字数和段落数，还能导出一份 Markdown 字数报告。

写开题报告、论文、公众号稿子的时候，经常遇到同一个问题：文件里明明是 3000 字，为什么 Word 统计出来是 3400 字？答案多半是标题的 `#`、加粗的 `**`、链接的网址、代码块都被算进了"字符"里。这个小工具就是来解决这件事的。

## 这个项目做什么

| 能力 | 说明 |
| --- | --- |
| 8 项统计指标 | 汉字、英文单词、数字、正文字数、字符数（含/不含空白）、段落、非空行、总行数 |
| 自动清洗 Markdown | 标题、加粗/斜体、链接（只留文字）、图片、代码块、引用、列表符号、内联 HTML 一并去掉 |
| 原文模式 | 加 `--raw` 按原文统计，可以和清洗后的结果对比"标记到底占了多少字" |
| JSON 输出 | 加 `--json`，方便被其他脚本或 Excel 二次处理 |
| 报告导出 | 加 `-o 报告.md`，直接生成一份可以粘进作业的统计表 |
| 编码兜底 | 依次尝试 UTF-8、UTF-8 BOM、GB18030，兼容 Windows 下另存的文稿 |

## 运行环境

- Python 3.8 及以上（用了 `from __future__ import annotations` 和 `list[str]` 类型标注）
- **不需要 pip 安装任何第三方库**，全部用标准库

先确认本机有 Python：

```bash
python --version
```

Windows 上如果提示找不到 `python`，可以试 `py --version`；两者都没有就装一个：

```powershell
winget install Python.Python.3.12
```

## 怎样运行

```bash
git clone https://github.com/Nick2026xd/md-wordcount.git
cd md-wordcount

# 1) 统计仓库自带示例文章
python wordcount.py sample/示例文章.md

# 2) 统计你自己的稿子（路径含空格时加引号）
python wordcount.py "D:\论文\开题报告.md"

# 3) 对比：不清洗 Markdown 标记
python wordcount.py sample/示例文章.md --raw

# 4) 输出 JSON（便于脚本调用）
python wordcount.py sample/示例文章.md --json

# 5) 生成 Markdown 报告文件
python wordcount.py sample/示例文章.md -o 字数报告.md
```

Windows 下如果 `python` 不可用，把命令里的 `python` 换成 `py` 即可。

示例输出（`sample/示例文章.md`，已清洗标记）：

```text
字数统计 · sample\示例文章.md
──────────────────────────────────
汉字                 223
英文单词               2
数字                   5
──────────────────────────────────
正文字数             230
字符数(不含空白)     272
字符数(含空白)       307
段落                  10
非空行                13
总行数                25
```

同一篇文章加 `--raw` 后：正文字数 256、字符数（含空白）433 —— 多了约 200 个字符，都是 Markdown 标记和网址，这就是"字数对不上"的来源。

## 命令行参数

| 参数 | 是否必填 | 说明 |
| --- | --- | --- |
| `file` | 必填 | 要统计的文件路径，支持 `.md` 和 `.txt` |
| `--raw` | 可选 | 不清洗 Markdown 标记，按原文统计 |
| `--json` | 可选 | 以 JSON 格式输出统计结果 |
| `-o, --output` | 可选 | 把结果写成 Markdown 报告文件 |
| `-v, --version` | 可选 | 显示版本号 |
| `-h, --help` | 可选 | 查看帮助 |

## 项目结构

```text
md-wordcount/
├── wordcount.py            # 主程序：清洗规则、统计逻辑、命令行入口
├── tests/
│   ├── __init__.py
│   └── test_wordcount.py   # 11 个单元测试
├── sample/
│   └── 示例文章.md          # 带标题/链接/代码块/引用的示例文稿
├── .gitignore
└── README.md
```

## 实现思路

1. **先清洗，再统计**。`clean_markdown()` 按固定顺序用正则擦除标记：代码块 → 行内代码 → 图片 → 链接 → 内联 HTML → 分隔线 → 标题 → 引用 → 列表符号 → 强调符号。顺序有讲究：图片 `![a](b)` 必须比链接先处理，否则会被当成链接留下 `!`；分隔线 `---` 必须比列表符号先处理。
2. **分项计数**。汉字按 `[\u3400-\u4dbf\u4e00-\u9fff]` 区间逐字匹配，英文按单词边界匹配，数字按数字串匹配。
3. **"正文字数"口径** = 汉字数 + 英文单词数 + 数字个数，对应论文里常说的"正文多少字"。
4. **输出对齐**。用 `unicodedata.east_asian_width()` 算出每个字符串在终端里占几列（一个汉字占 2 列），再补空格，避免中文标签把数字列挤歪。
5. **编码兜底**。`read_text()` 依次试 UTF-8 → UTF-8 BOM → GB18030，都不行才报错。

## 运行测试

```bash
python -m unittest discover -s tests
```

预期结果：`Ran 11 tests ... OK`。测试覆盖了 6 种 Markdown 标记清洗、汉字计数、段落计数、空文件、原文/清洗两种模式差异等情况。

## 已知限制

- 只支持 `.md` / `.txt`，`.docx` / `.pdf` 请先另存为 Markdown 或纯文本。
- Markdown 表格里的 `|` 会被当作普通字符计入字符数（汉字数不受影响）。
- 数学公式、脚注引用标记 `[^1]` 按普通字符处理，未单独剔除。
- 英文缩写按"单词"计（如 `GB/T` 记为 2 个单词）。

## 更新记录

- **v1.0.0**：完成基础统计（汉字、字符数、段落）和命令行入口。
- **v1.1.0**：增加 Markdown 标记清洗、`--raw` / `--json` / `-o` 三个参数、11 个单元测试，README 补充实现思路与限制说明。
