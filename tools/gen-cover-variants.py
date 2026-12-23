# -*- coding: utf-8 -*-
"""Уменьшенные копии обложек проектов для карточек каталога: cover-480.webp и cover-800.webp
рядом с cover.webp. Исходная обложка остаётся для страницы проекта и самых плотных экранов.
Запуск после добавления или замены обложки:  python tools/gen-cover-variants.py
Нужен Pillow:  pip install pillow
Копия перезаписывается, только если обложка новее её (или копии нет)."""
import glob
import os

from PIL import Image

WIDTHS = (480, 800)


def variants(cover):
    base = cover[:-len('.webp')]
    return ['%s-%d.webp' % (base, w) for w in WIDTHS]


made = 0
for cover in sorted(glob.glob(os.path.join('assets', 'img', 'projects', '*', 'cover.webp'))):
    outs = variants(cover)
    if all(os.path.exists(o) and os.path.getmtime(o) >= os.path.getmtime(cover) for o in outs):
        continue
    with Image.open(cover) as im:
        for out, w in zip(outs, WIDTHS):
            if im.width <= w:
                print('ПРОПУЩЕНО (обложка уже не шире %d px): %s' % (w, out.replace(os.sep, '/')))
                continue
            h = int(round(im.height * w / float(im.width)))
            im.resize((w, h), Image.LANCZOS).save(out, 'WEBP', quality=80, method=6)
            print('создано: %s  (%dx%d, %d КБ)' % (out.replace(os.sep, '/'), w, h, os.path.getsize(out) // 1024))
            made += 1
print('готово, файлов создано:', made)
