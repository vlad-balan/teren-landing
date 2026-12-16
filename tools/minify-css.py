# -*- coding: utf-8 -*-
"""
Безопасная минификация assets/css/style.css:
  - читаемый исходник сохраняется рядом как style.dev.css;
  - из style.css убираются комментарии и лишние пробелы (строки не трогаются);
  - значения правил не преобразуются (только пробелы/комментарии).
Запуск: python tools/minify-css.py
"""
import gzip
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'css', 'style.css')
DEV = os.path.join(ROOT, 'assets', 'css', 'style.dev.css')


def minify(src):
    out = []
    i, n = 0, len(src)
    in_str = None
    while i < n:
        c = src[i]
        if in_str:
            out.append(c)
            if c == '\\' and i + 1 < n:
                out.append(src[i + 1])
                i += 2
                continue
            if c == in_str:
                in_str = None
            i += 1
            continue
        if c in ('"', "'"):
            in_str = c
            out.append(c)
            i += 1
            continue
        if c == '/' and i + 1 < n and src[i + 1] == '*':
            j = src.find('*/', i + 2)
            i = n if j == -1 else j + 2
            out.append(' ')
            continue
        out.append(c)
        i += 1

    css = ''.join(out)
    parts = re.split(r'("(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')', css)
    css = ''.join(p if p[:1] in ('"', "'") else re.sub(r'\s+', ' ', p) for p in parts)
    css = re.sub(r'\s*([{}:;,>~])\s*', r'\1', css)
    css = re.sub(r'\}\s*;', '}', css)
    return css.strip()


def main():
    # источник правок — dev-файл; минифицированная версия пишется в style.css
    src = io.open(DEV, encoding='utf-8').read() if os.path.exists(DEV) else io.open(SRC, encoding='utf-8').read()

    if not os.path.exists(DEV):
        io.open(DEV, 'w', encoding='utf-8', newline='\n').write(src)
        dev_note = 'исходник сохранён как style.dev.css'
    else:
        dev_note = 'источник: style.dev.css'

    css = minify(src)
    io.open(SRC, 'w', encoding='utf-8', newline='\n').write(css)

    raw_before = len(src.encode('utf-8'))
    raw_after = len(css.encode('utf-8'))
    gz_before = len(gzip.compress(src.encode('utf-8'), 9))
    gz_after = len(gzip.compress(css.encode('utf-8'), 9))
    print(f'сырой размер: {raw_before} → {raw_after} байт (−{100 - raw_after * 100 // raw_before}%)')
    print(f'в gzip (трансфер): {gz_before} → {gz_after} байт (−{100 - gz_after * 100 // gz_before}%)')
    print(f'скобки: откр. {css.count("{")} | закр. {css.count("}")}')
    print(dev_note)


if __name__ == '__main__':
    main()
