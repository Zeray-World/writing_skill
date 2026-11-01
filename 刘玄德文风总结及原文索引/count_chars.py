#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""统计粘贴文本的汉字数、字符数、段数、句数。"""

import argparse
import json
import re
import sys

HAN_RE = re.compile(r'[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]')
HAN_EXT_RE = re.compile(r'[\U00020000-\U0002FA1F]')
SENT_RE = re.compile(r'[。！？!?]+')


def read_text(args):
    if args.file and args.text is not None:
        raise ValueError('text 和 --file 只能给一个')
    if args.file:
        with open(args.file, 'r', encoding='utf-8') as f:
            return f.read()
    if args.text is not None:
        return args.text
    if sys.stdin.isatty():
        raise ValueError('没有输入：请贴文本、用 -f 指定文件，或通过管道传入')
    text = sys.stdin.read()
    if not text.strip():
        raise ValueError('没有输入：请贴文本、用 -f 指定文件，或通过管道传入')
    return text


def strip_title(text):
    lines = text.splitlines()
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i < len(lines) and re.match(r'^#\s+', lines[i]):
        i += 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    return '\n'.join(lines[i:])


def count_text(text):
    han = len(HAN_RE.findall(text)) + len(HAN_EXT_RE.findall(text))
    chars = len(re.sub(r'\s', '', text))
    paragraphs = [p for p in re.split(r'\n\s*\n', text.strip()) if p.strip()]
    sentences = [s for s in SENT_RE.split(text) if s.strip()]
    return {
        'han': han,
        'chars': chars,
        'paragraphs': len(paragraphs),
        'sentences': len(sentences),
        'avg_sentence': round(han / len(sentences), 1) if sentences else 0.0,
        'avg_paragraph': round(han / len(paragraphs), 1) if paragraphs else 0.0,
    }


def main():
    parser = argparse.ArgumentParser(description='统计粘贴文本的字数。')
    parser.add_argument('text', nargs='?', help='直接粘贴的正文')
    parser.add_argument('-f', '--file', help='从 UTF-8 文件读取')
    parser.add_argument('--skip-title', action='store_true', help='跳过开头的 Markdown 标题行')
    parser.add_argument('-j', '--json', action='store_true', help='输出 JSON')
    args = parser.parse_args()

    try:
        text = read_text(args)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f'错误：{exc}', file=sys.stderr)
        if isinstance(exc, ValueError):
            parser.print_help(sys.stderr)
            return 2
        return 1

    if not text.strip():
        print('错误：没有输入：正文是空的', file=sys.stderr)
        parser.print_help(sys.stderr)
        return 2

    if args.skip_title:
        text = strip_title(text)

    result = count_text(text)
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(
            f"汉字：{result['han']}｜字符：{result['chars']}（不含空白）"
            f"｜段落：{result['paragraphs']}｜句子：{result['sentences']}"
            f"｜句均：{result['avg_sentence']}｜段均：{result['avg_paragraph']}"
        )
    return 0


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
        sys.stdin.reconfigure(encoding='utf-8', errors='replace')
    except AttributeError:
        pass
    sys.exit(main())
