# -*- coding: utf-8 -*-
"""wordcount.py 的单元测试：python -m unittest discover -s tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from wordcount import analyze, clean_markdown  # noqa: E402


class TestCleanMarkdown(unittest.TestCase):
    def test_code_block_removed(self):
        text = "正文\n\n```python\nprint(1)\n```\n\n结尾"
        self.assertNotIn("print", clean_markdown(text))

    def test_inline_code_removed(self):
        self.assertEqual(clean_markdown("偏差率为 `3.7%` 左右"), "偏差率为  左右")

    def test_link_keeps_text_only(self):
        self.assertEqual(clean_markdown("见[国家标准](https://x.cn/a)"), "见国家标准")

    def test_image_removed(self):
        self.assertEqual(clean_markdown("图![架构图](a.png)如下"), "图如下")

    def test_heading_and_emphasis_removed(self):
        self.assertEqual(clean_markdown("## 一、**重点**"), "一、重点")

    def test_quote_and_list_markers_removed(self):
        self.assertEqual(clean_markdown("> 引用\n1. 第一项"), "引用\n第一项")


class TestAnalyze(unittest.TestCase):
    def test_hanzi_count(self):
        self.assertEqual(analyze("高校财务治理")["汉字"], 6)

    def test_paragraph_count(self):
        self.assertEqual(analyze("第一段\n\n第二段\n\n\n第三段")["段落"], 3)

    def test_empty_text(self):
        result = analyze("")
        self.assertEqual(result["汉字"], 0)
        self.assertEqual(result["正文字数"], 0)
        self.assertEqual(result["总行数"], 0)

    def test_clean_mode_counts_less_than_raw(self):
        text = "# 标题\n\n**加粗**的文字和 `代码`。"
        self.assertLess(analyze(text)["字符数_含空白"], analyze(text, clean=False)["字符数_含空白"])

    def test_english_and_number_counted(self):
        result = analyze("预算执行率 3.7% 来自 SPSS 分析")
        self.assertEqual(result["英文单词"], 1)
        self.assertEqual(result["数字"], 1)


if __name__ == "__main__":
    unittest.main()
