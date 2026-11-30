#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""md-wordcount：统计文本文件的中文字数、字符数和段落数。

用法示例：
    python wordcount.py sample/示例文章.md
    python wordcount.py "D:\\论文\\开题报告.md"

只用 Python 标准库，不需要 pip 安装任何依赖。
"""

import argparse
import re
import sys
import unicodedata
from pathlib import Path

__version__ = "1.0.0"

HANZI = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")   # 汉字区间
BLANK_LINE = re.compile(r"\n[ \t]*\n")                # 空行 -> 段落分隔


def analyze(text: str) -> dict:
    """统计一段文本的字数信息。"""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    hanzi = len(HANZI.findall(text))
    non_empty_lines = [line for line in text.split("\n") if line.strip()]
    paragraphs = [p for p in BLANK_LINE.split(text) if p.strip()]

    return {
        "汉字": hanzi,
        "字符数_不含空白": len(re.sub(r"\s", "", text)),
        "字符数_含空白": len(text),
        "段落": len(paragraphs),
        "非空行": len(non_empty_lines),
        "总行数": text.count("\n") + 1 if text else 0,
    }


def read_text(path: Path) -> str:
    """按 UTF-8 -> UTF-8 BOM -> GB18030 的顺序尝试解码。"""
    raw = path.read_bytes()
    for encoding in ("utf-8", "utf-8-sig", "gb18030"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("utf-8", raw, 0, len(raw), "无法识别文件编码，请另存为 UTF-8")


def _display_width(text: str) -> int:
    """按终端显示宽度算（一个汉字占 2 列），否则中文列对不齐。"""
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)


def _pad(text: str, width: int) -> str:
    return text + " " * max(0, width - _display_width(text))


def format_text(result: dict, source: str) -> str:
    lines = [f"字数统计 · {source}", "─" * 34]
    for name, value in result.items():
        lines.append(_pad(name, 18) + f"{value:>8,}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wordcount.py",
        description="统计文本文件的中文字数、字符数和段落数。",
    )
    parser.add_argument("file", type=Path, help="要统计的文件路径")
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

    print(format_text(analyze(text), str(args.file)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
