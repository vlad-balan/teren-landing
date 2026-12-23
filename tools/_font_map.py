# -*- coding: utf-8 -*-
"""Карта шрифтов: какие файлы какие семейства/веса/подмножества."""
import io
import re

css = io.open('assets/fonts/fonts.dev.css', encoding='utf-8').read()
out = []
for m in re.finditer(r'@font-face \{([^}]*)\}', css):
    b = m.group(1)
    fam = re.search(r"font-family:\s*'([^']+)'", b)
    w = re.search(r'font-weight:\s*(\d+)', b)
    u = re.search(r'url\(([^)]+)\)', b)
    ur = re.search(r'unicode-range:\s*([^;]+)', b)
    if fam and u:
        # U+0400–045F — базовая кириллица (А–я); U+0460–052F — «кириллица расширенная»,
        # её символов на сайте нет, поэтому такие файлы для прелоада не годятся.
        rng = ur.group(1) if ur else ''
        if '0400-045F' in rng:
            subset = 'cyr'
        elif '0460' in rng:
            subset = 'cyr-ext'
        else:
            subset = 'lat'
        out.append((fam.group(1), w.group(1) if w else '?', subset, u.group(1)))

uniq = sorted(set(out))
print('уникальных файлов шрифтов:', len(uniq))
for k in uniq:
    print(k)
