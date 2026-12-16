# -*- coding: utf-8 -*-
"""
Страница /besedki «Беседки под ключ» — каталог-страница по образцу /doma:
цены и планировки (таблица), карточки проектов, FAQ, CTA, кросслинки.
Запуск: python tools/create-besedki.py
"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://derevo-777.ru'

TITLE = 'Беседки под ключ — цены и проекты | Династия Дерева'
DESC = ('Беседки под ключ в Москве и МО: тёплые всесезонные и летние, с печным '
        'комплексом и панорамным остеклением. Смета в договоре, гарантия 5 лет.')
CANON = BASE + '/besedki'

TABLE_ROWS = [
    ('Беседка «Лофт» 8×5', '8×5 м', '40 м²', '2 200 000 ₽', 'projects/besedka-chiverevo'),
    ('Беседка «Атриум» 5×8', '5×8 м', '52 м²', 'по запросу', 'projects/klasik-besedka'),
    ('Беседка «Дебаркадер» 6×17,5', '6×17,5 м', '105 м²', '5 775 000 ₽', 'projects/besedka-miloradovo'),
    ('Беседка «Версаль» 14×12', '14×12 м', '128 м²', '3 960 000 ₽', 'projects/besedka-14x12'),
]


def table_html():
    rows = []
    for name, size, area, price, href in TABLE_ROWS:
        price_cell = f'<b>{price}</b>' if price != 'по запросу' else 'по запросу'
        rows.append(f'      <tr><td>{name}</td><td>{size}</td><td>{area}</td>'
                    f'<td>{price_cell}</td><td><a href="{href}">смотреть</a></td></tr>')
    return ('    <div class="seo-table-wrap">\n      <table class="seo-table">\n      <thead>\n'
            '        <tr><th>Беседка</th><th>Размер</th><th>Площадь</th><th>Цена под ключ</th><th></th></tr>\n'
            '      </thead>\n      <tbody>\n' + '\n'.join(rows) + '\n      </tbody>\n      </table>\n    </div>')


MAIN = """<main>

<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Хлебные крошки">
      <a href="/">Главная</a>
      <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg>
      <span>Беседки</span>
    </nav>
    <h1 class="section__title">Беседки под&nbsp;ключ в&nbsp;Москве и&nbsp;Московской области</h1>
    <p class="section__lead">Тёплые всесезонные и&nbsp;летние беседки с&nbsp;печным комплексом, панорамным остеклением и&nbsp;террасой. Проект, фундамент, каркас и&nbsp;кровля — в&nbsp;одних руках, смета фиксируется в&nbsp;договоре.</p>
  </div>
</section>

<section class="section" style="padding-top: clamp(28px, 4vw, 48px);">
  <div class="container">
    <h2 class="section__title">Беседки: цены и&nbsp;планировки</h2>
    <p>Цена в&nbsp;каждой карточке — стоимость строительства под&nbsp;ключ с&nbsp;фундаментом. Проект адаптируем под&nbsp;ваш участок: поменяем планировку, добавим террасу, печной комплекс или&nbsp;панорамное остекление.</p>
""" + table_html() + """

    <h3>Тёплая всесезонная или летняя: что выбрать</h3>
    <p>Тёплая беседка — это утеплённый каркас, тёплый пол и&nbsp;печной комплекс: ей&nbsp;пользуются круглый год, включая Новый год. Летняя легче и&nbsp;дешевле: панорамное остекление или&nbsp;открытая терраса, где&nbsp;главное — воздух и&nbsp;вид на&nbsp;участок. Оба варианта проектируем с&nbsp;полной рабочей документацией — фундамент (обычно винтовые сваи), каркас, кровля и&nbsp;электрика прописаны до&nbsp;гвоздя.</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <div class="projects__grid">
CARDS
    </div>
  </div>
</section>

<section class="section section--sand">
  <div class="container">
    <h2 class="section__title">Что входит в&nbsp;беседку под&nbsp;ключ</h2>
    <ul class="pd-features">
      <li>Фундамент — винтовые сваи Ø108 с&nbsp;расчётом по&nbsp;грунту</li>
      <li>Каркас из&nbsp;сухой строганой доски камерной сушки</li>
      <li>Кровля — по&nbsp;проекту: плоская, двускатная или&nbsp;многощипцовая</li>
      <li>Тёплый пол, электрика и&nbsp;освещение — с&nbsp;планом электрооборудования</li>
      <li>Печной комплекс: мангал, казан, топка — по&nbsp;задаче клиента</li>
      <li>Терраса с&nbsp;настилом из&nbsp;ДПК и&nbsp;ограждениями</li>
    </ul>
    <p>Полная рабочая документация: планы, разрезы, узлы, спецификации материалов. Стройка — 20–45&nbsp;дней в&nbsp;зависимости от&nbsp;проекта, гарантия 5&nbsp;лет по&nbsp;договору.</p>
  </div>
</section>

<section class="section section--sand">
  <div class="container">
    <header class="section__head">
      <p class="section__eyebrow">Вопросы и ответы</p>
      <h2 class="section__title">Частые вопросы о&nbsp;беседках под&nbsp;ключ</h2>
    </header>
    <div class="faq__list">
      <details class="faq__item"><summary>Какая беседка лучше — тёплая или летняя?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>Зависит от задач: тёплая всесезонная — это полноценная гостиная на участке с печным комплексом и тёплым полом, ей пользуются круглый год. Летняя дешевле и строится быстрее, но в мороз в ней некомфортно. Определиться помогает бюджет и как часто вы бываете на участке зимой.</p></details>
      <details class="faq__item"><summary>Какой фундамент нужен под беседку?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>Обычно винтовые сваи Ø108: они подходят для большинства грунтов, не требуют земляных работ и ставятся за один день. На скальных плотных грунтах возможен мелкозаглублённый вариант — решает геология участка.</p></details>
      <details class="faq__item"><summary>Сколько стоит беседка под ключ?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>Наши реализованные проекты — от 2,2 до 5,8 млн ₽ в зависимости от площади и оснащения. В смету входит фундамент, каркас, кровля, электрика и отделка. Цена фиксируется в договоре и не растёт в процессе.</p></details>
      <details class="faq__item"><summary>Какие сроки строительства?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>20–45 дней в зависимости от проекта: лёгкая летняя беседка — быстрее, тёплая всесезонная с печным комплексом — дольше. За каждый день просрочки по нашей вине платим неустойку 0,1% от сметы — прописано в договоре.</p></details>
    </div>
  </div>
</section>

<section class="section section--sand">
  <div class="container pd-full" style="background: var(--pine);">
    <div>
      <b>Рассчитаем беседку под ваш участок</b>
      <span>проект, смета и график — бесплатно, после выезда инженера</span>
    </div>
    <a class="btn btn--terra" href="/#cta">Получить расчет <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>
  </div>
</section>

<section class="section tech-projects">
  <div class="container">
    <h2 class="section__title" style="font-size: clamp(22px, 3vw, 30px);">Другие постройки и технологии</h2>
    <p style="margin: 12px 0 18px; line-height: 1.9;">
      <a class="pd-crosslinks-link" href="/doma" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Дома</a><a class="pd-crosslinks-link" href="/bani" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Бани</a>
      <a class="pd-crosslinks-link" href="/mangalnye-zony" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Мангальные зоны</a>
      <a class="pd-crosslinks-link" href="/fundamenty" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Фундаменты</a>
      <a class="pd-crosslinks-link" href="/projects" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none;">Все проекты</a>
    </p>
  </div>
</section>

</main>"""

FAQ_JSONLD = """  <script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Какая беседка лучше — тёплая или летняя?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Тёплая всесезонная — это утеплённая гостиная на участке с печным комплексом и тёплым полом, ей пользуются круглый год. Летняя дешевле и строится быстрее, но в мороз в ней некомфортно."
      }
    },
    {
      "@type": "Question",
      "name": "Какой фундамент нужен под беседку?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Обычно винтовые сваи Ø108: подходят для большинства грунтов, не требуют земляных работ и ставятся за один день. На плотных скальных грунтах возможен мелкозаглублённый вариант — решает геология участка."
      }
    },
    {
      "@type": "Question",
      "name": "Сколько стоит беседка под ключ?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Реализованные проекты — от 2,2 до 5,8 млн ₽ в зависимости от площади и оснащения. В смету входит фундамент, каркас, кровля, электрика и отделка, цена фиксируется в договоре."
      }
    },
    {
      "@type": "Question",
      "name": "Какие сроки строительства беседки?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "20–45 дней в зависимости от проекта. За каждый день просрочки по вине подрядчика платим неустойку 0,1% от сметы — прописано в договоре."
      }
    }
  ]
}
</script>"""


def build():
    src = io.open(os.path.join(ROOT, 'doma.html'), encoding='utf-8').read()
    idx = io.open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

    # карточки беседок из каталога главной — берём целиком секцию «Беседки»
    m = re.search(r'<section class="cat-group">\s*<h2 class="cat-group__title">Беседки</h2>\s*<div class="projects__grid">([\s\S]*?)</div>\s*</section>', idx)
    assert m, 'секция Беседки в index не найдена'
    cards = m.group(1)

    main = MAIN.replace('CARDS', cards.strip())

    # --- head: SEO-поля ---
    h = re.sub(r'<title>.*?</title>', '<title>' + TITLE + '</title>', src, count=1, flags=re.S)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="' + CANON + '">', h, count=1)
    m = re.search(r'<meta name="keywords" content="[^"]*">', h)
    h = h[:m.start()] + ('<meta name="keywords" content="беседки под ключ, беседка для дачи, тёплая беседка, '
                         'беседка с барбекю, беседка с печью, летняя беседка, закрытая беседка, '
                         'беседка в Москве и МО, проект беседки, строительство беседки">') + h[m.end():]
    m = re.search(r'<meta name="description" content="[^"]*">', h)
    assert m, 'нет meta description'
    assert len(DESC) <= 160, 'description длиннее 160'
    h = h[:m.start()] + '<meta name="description" content="' + DESC + '">' + h[m.end():]

    # --- JSON-LD: Article/Author/даты — убрать, og и BreadcrumbList собрать ---
    m = re.search(r'<script type="application/ld\+json">\{\s*"@context": "https://schema\.org",\s*"@type": "Article"(?:(?!</script>).)*?</script>\n?', h, re.S)
    if m:
        h = h[:m.start()] + h[m.end():]
    for pat in [r'  <meta name="author" content="[^"]*">\n',
                r'  <meta property="article:published_time" content="[^"]*">\n',
                r'  <meta property="article:modified_time" content="[^"]*">\n']:
        h = re.sub(pat, '', h, count=1)

    h = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + TITLE + '">', h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + DESC + '">', h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="' + CANON + '">', h, count=1)

    # BreadcrumbList: Главная -> Беседки
    m_crumb = re.search(r'<script type="application/ld\+json">\s*\{(?:(?!</script>).)*?"BreadcrumbList"(?:(?!</script>).)*?</script>', h, re.S)
    assert m_crumb, 'BreadcrumbList не найден'
    crumb = ('<script type="application/ld+json">\n'
             + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                           "itemListElement": [
                               {"@type": "ListItem", "position": 1, "name": "Главная", "item": BASE + '/'},
                               {"@type": "ListItem", "position": 2, "name": "Беседки", "item": CANON}]},
                          ensure_ascii=False, indent=2)
             + '\n</script>')
    h = h[:m_crumb.start()] + crumb + h[m_crumb.end():]

    # FAQPage JSON-LD
    m = re.search(r'<script type="application/ld\+json">\s*\{(?:(?!</script>).)*?"FAQPage"(?:(?!</script>).)*?</script>', h, re.S)
    assert m, 'FAQ JSON-LD не найден'
    h = h[:m.start()] + FAQ_JSONLD + h[m.end():]

    # --- main: свежий контент ---
    start = h.index('<main')
    end = h.index('</main>') + len('</main>')
    h = h[:start] + main + h[end:]

    # --- футер: Беседки -> /besedki на самой странице ---
    h = h.replace('<a href="/doma">Дома</a>', '<a href="/doma">Дома</a>')
    h = h.replace('<a href="/#projects">Беседки</a>', '<a href="/besedki">Беседки</a>')

    out = os.path.join(ROOT, 'besedki.html')
    io.open(out, 'w', encoding='utf-8', newline='\n').write(h)
    print('besedki.html создана,', os.path.getsize(out) // 1024, 'КБ')


if __name__ == '__main__':
    build()
