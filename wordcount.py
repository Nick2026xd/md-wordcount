#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md-wordcount：统计 Markdown / 纯文本文件的中文字数、段落数。

用法示例：
    python wordcount.py sample/示例文章.md
    python wordcount.py sample/示例文章.md --raw        # 不清洗 Markdown 标记
    python wordcount.py sample/示例文章.md --json       # 输出 JSON，便于脚本调用
    python wordcount.py sample/示例文章.md -o 字数报告.md

只用 Python 标准库，不需要 pip 安装任何依赖。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

__version__ = "1.1.0"

# ---------------------------------------------------------------- Markdown 清洗
# 思路：论文写多了以后，正文里混着标题 #、加粗 **、链接、代码块，
# 直接 len() 会把标记符号也算成“字”，所以先按规则擦掉标记、保留可见文字。

FENCED_CODE = re.compile(r"^[ \t]*```.*?^[ \t]*```[ \t]*$", re.M | re.S)  # 代码块整段丢弃
INLINE_CODE = re.compile(r"`[^`\n]*`")                                    # 行内代码
IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")                               # 图片整体丢弃
LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")                               # 链接只留文字
HTML_TAG = re.compile(r"</?[a-zA-Z][^>\n]*>")                             # 内联 HTML
HR = re.compile(r"^[ \t]{0,3}(?:-{3,}|\*{3,}|_{3,})[ \t]*$", re.M)        # 分隔线
HEADING = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]*", re.M)                    # 标题 #
QUOTE = re.compile(r"^[ \t]{0,3}>[ \t]?", re.M)                           # 引用 >
LIST_MARK = re.compile(r"^[ \t]*(?:[-*+]|\d+[.)])[ \t]+", re.M)           # 列表符号
EMPHASIS = re.compile(r"\*\*|__|~~|\*|_")                                 # 强调符号

HANZI = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")                       # 汉字
ENGLISH_WORD = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")                # 英文单词
DIGIT_RUN = re.compile(r"\d+(?:\.\d+)?")                                  # 数字
BLANK_LINE = re.compile(r"\n[ \t]*\n")


def clean_markdown(text: str) -> str:
    """去掉常见的 Markdown 标记，只保留人眼能看到的文字。"""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = FENCED_CODE.sub("", text)
    text = INLINE_CODE.sub("", text)
    text = IMAGE.sub("", text)          # 必须排在 LINK 之前
    text = LINK.sub(r"\1", text)
    text = HTML_TAG.sub("", text)
    text = HR.sub("", text)             # 必须排在 LIST_MARK 之前
    text = HEADING.sub("", text)
    text = QUOTE.sub("", text)
    text = LIST_MARK.sub("", text)
    text = EMPHASIS.sub("", text)
    return text


# -------------------------------------------------------------------- 统计逻辑

def analyze(text: str, clean: bool = True) -> dict:
    """返回一组统计数字；clean=False 时原样统计（含 Markdown 标记）。"""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if clean:
        text = clean_markdown(text)

    hanzi = len(HANZI.findall(text))
    english_words = len(ENGLISH_WORD.findall(text))
    numbers = len(DIGIT_RUN.findall(text))
    non_empty_lines = [line for line in text.split("\n") if line.strip()]
    paragraphs = [p for p in BLANK_LINE.split(text) if p.strip()]

    return {
        "汉字": hanzi,
        "英文单词": english_words,
        "数字": numbers,
        "正文字数": hanzi + english_words + numbers,
        "字符数_不含空白": len(re.sub(r"\s", "", text)),
        "字符数_含空白": len(text),
        "段落": len(paragraphs),
        "非空行": len(non_empty_lines),
        "总行数": text.count("\n") + 1 if text else 0,
    }


def read_text(path: Path) -> str:
    """按 UTF-8 → UTF-8 BOM → GBK 的顺序尝试解码，兼容 Windows 下另存的文稿。"""
    raw = path.read_bytes()
    for encoding in ("utf-8", "utf-8-sig", "gb18030"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("utf-8", raw, 0, len(raw), "无法识别文件编码，请另存为 UTF-8")


# -------------------------------------------------------------------- 输出格式

def _display_width(text: str) -> int:
    """按终端显示宽度算（一个汉字占 2 列），否则中文列对不齐。"""
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)


def _pad(text: str, width: int) -> str:
    return text + " " * max(0, width - _display_width(text))


def format_text(result: dict, source: str) -> str:
    lines = [f"字数统计 · {source}", "─" * 34]
    lines.append(_pad("汉字", 16) + f"{result['汉字']:>8,}")
    lines.append(_pad("英文单词", 16) + f"{result['英文单词']:>8,}")
    lines.append(_pad("数字", 16) + f"{result['数字']:>8,}")
    lines.append("─" * 34)
    lines.append(_pad("正文字数", 16) + f"{result['正文字数']:>8,}")
    lines.append(_pad("字符数(不含空白)", 16) + f"{result['字符数_不含空白']:>8,}")
    lines.append(_pad("字符数(含空白)", 16) + f"{result['字符数_含空白']:>8,}")
    lines.append(_pad("段落", 16) + f"{result['段落']:>8,}")
    lines.append(_pad("非空行", 16) + f"{result['非空行']:>8,}")
    lines.append(_pad("总行数", 16) + f"{result['总行数']:>8,}")
    return "\n".join(lines)


def format_report(result: dict, source: str, mode: str) -> str:
    rows = "\n".join(f"| {name} | {value:,} |" for name, value in result.items())
    return (
        f"# 字数统计报告\n\n"
        f"- 文件：`{source}`\n"
        f"- 统计方式：{mode}\n\n"
        f"| 指标 | 数值 |\n| --- | ---: |\n{rows}\n"
    )


# ------------------------------------------------------------------- 命令行入口

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wordcount.py",
        description="统计 Markdown / 纯文本文件的中文字数、段落数。",
    )
    parser.add_argument("file", type=Path, help="要统计的文件路径")
    parser.add_argument("--raw", action="store_true", help="不清洗 Markdown 标记，按原文统计")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出")
    parser.add_argument("-o", "--output", type=Path, help="把结果写成 Markdown 报告文件")
    parser.add_argument("-v", "--version", action="version", version=f"md-wordcount {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if not args.file.is_file():
        print(f"错误：找不到文件 {args.file}", file=sys.stderr)
        return 1

    try:
        text = read_text(args.file)
    except UnicodeDecodeError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1

    clean = not args.raw
    result = analyze(text, clean=clean)

    if args.json:
        payload = dict(result, 文件=str(args.file), 方式="清洗后" if clean else "原文")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(format_text(result, str(args.file)))

    if args.output:
        mode = "清洗 Markdown 标记后统计" if clean else "按原文统计（含标记）"
        report = format_report(result, str(args.file), mode)
        args.output.write_text(report, encoding="utf-8")
        print(f"\n报告已写入：{args.output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
