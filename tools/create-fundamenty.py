# -*- coding: utf-8 -*-
"""
Хаб «Фундаменты» — страница /fundamenty (сборка из шаблона статей).
Запуск: python tools/create-fundamenty.py
"""
import io
import os
import re
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://derevo-777.ru'

TITLE = 'Фундаменты под ключ — плита, лента, сваи | Династия Дерева'
DESC = ('Фундаменты под ключ в Москве и МО: монолитная плита, ленточный и свайный. '
        'Расчёт по геологии участка, фиксированная смета в договоре, гарантия 5 лет.')
CANON = BASE + '/fundamenty'

MAIN = """<main class="tech-page">

<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Хлебные крошки">
      <a href="/">Главная</a>
      <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg>
      <span>Фундаменты</span>
    </nav>
    <h1 class="section__title">Фундаменты под&nbsp;ключ в&nbsp;Москве и&nbsp;МО</h1>
    <p class="section__lead">Монолитная плита, ленточный и&nbsp;свайный фундаменты для&nbsp;домов, бань и&nbsp;беседок. Тип выбираем по&nbsp;геологии участка и&nbsp;весу постройки — цена фиксируется в&nbsp;договоре.</p>
  </div>
</section>

<section class="section" style="padding-top: clamp(28px, 4vw, 48px);">
  <div class="container seo-text">
    <p>Фундамент — треть бюджета стройки и&nbsp;основа ресурса всего дома. Тип основания мы&nbsp;выбираем не&nbsp;«по&nbsp;привычке», а&nbsp;по&nbsp;результатам геологии участка: тип грунта, уровень грунтовых вод, глубина промерзания и&nbsp;вес постройки. Ниже — три фундамента, которые мы&nbsp;проектируем и&nbsp;строим чаще всего, и&nbsp;задачи, под&nbsp;которые каждый из&nbsp;них подходит лучше всего.</p>

    <h2>Монолитная плита: для&nbsp;слабых и&nbsp;пучинистых грунтов</h2>
    <div class="media-band"><img src="assets/img/foundations/plita-hero.webp" alt="Монолитная плита — армирование и заливка" loading="lazy"></div>
    <p>Железобетонная плита подо всей площадью дома «плавает» вместе с&nbsp;грунтом — лёд и&nbsp;морозное пучение ей&nbsp;не&nbsp;страшны. Черновой пол уже&nbsp;в&nbsp;комплекте, толщина 200–300&nbsp;мм по&nbsp;расчёту, заливка за&nbsp;один день с&nbsp;вибрированием.</p>
    <ul class="pd-features">
      <li>Слабые, водонасыщенные и&nbsp;пучинистые грунты</li>
      <li>Черновой пол в&nbsp;комплекте плиты</li>
      <li>Заливка за&nbsp;один день, зимнее бетонирование по&nbsp;СП</li>
    </ul>
    <p><a class="pd-crosslinks-link" href="/fundament-plita" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none;">Подробно про монолитную плиту →</a></p>

    <h2>Ленточный фундамент: для&nbsp;каменных домов и&nbsp;подвала</h2>
    <div class="media-band"><img src="assets/img/foundations/lenta.webp" alt="Ленточный фундамент в опалубке" loading="lazy"></div>
    <p>Железобетонная лента подо всеми несущими стенами — проверенное решение для&nbsp;домов из&nbsp;газоблока, керамоблока и&nbsp;кирпича. Если в&nbsp;плане подвал или&nbsp;цокольный этаж — лента почти всегда лучший выбор по&nbsp;цене. Ресурс при&nbsp;правильном дренаже — 100+&nbsp;лет.</p>
    <ul class="pd-features">
      <li>Каменные дома, дома с&nbsp;подвалом</li>
      <li>Глубина 50–180 см по&nbsp;расчёту</li>
      <li>Бетон М300+, армирование 12–14 мм</li>
    </ul>
    <p><a class="pd-crosslinks-link" href="/fundament-lenta" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none;">Подробно про ленточный фундамент →</a></p>

    <h2>Свайный фундамент: для&nbsp;рельефа и&nbsp;лёгких построек</h2>
    <div class="media-band"><img src="assets/img/foundations/svai-hero.webp" alt="Свайный фундамент на рельефном участке" loading="lazy"></div>
    <p>Сваи опираются на&nbsp;плотные слои грунта, поэтому дом уверенно стоит на&nbsp;рельефных участках, торфяниках и&nbsp;берегах. Монтаж занимает 1–3&nbsp;дня без&nbsp;земляных работ: забирка, обвязка — и&nbsp;сразу можно строить.</p>
    <ul class="pd-features">
      <li>Рельеф, торфяники, перепады высот</li>
      <li>Бани, беседки и&nbsp;лёгкие каркасные дома</li>
      <li>Монтаж 1–3 дня, без&nbsp;грязи и&nbsp;объёмной земляной работы</li>
    </ul>
    <p><a class="pd-crosslinks-link" href="/fundament-svai" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none;">Подробно про свайный фундамент →</a></p>

    <h2>Как мы&nbsp;выбираем тип фундамента</h2>
    <p>Алгоритм простой и&nbsp;одинаковый для&nbsp;всех объектов: геология участка → вес постройки из&nbsp;проекта → уровень грунтовых вод и&nbsp;глубина промерзания → расчёт по&nbsp;СП&nbsp;→ смета. Итог фиксируем в&nbsp;договоре: цена не&nbsp;вырастет в&nbsp;процессе, а&nbsp;за&nbsp;просрочку платим неустойку 0,1&nbsp;% от&nbsp;сметы за&nbsp;день.</p>
    <div class="tech__note"><b>Важно понимать:</b> без геологии выбор фундамента — это лотерея. Один и&nbsp;тот&nbsp;же дом на&nbsp;соседних участках может требовать плиту и&nbsp;сваи — разница в&nbsp;цене основания доходит до&nbsp;двух раз, и&nbsp;в&nbsp;обе стороны ошибаться дорого.</div>
  </div>
</section>

<section class="section section--sand">
  <div class="container">
    <header class="section__head">
      <p class="section__eyebrow">Вопросы и ответы</p>
      <h2 class="section__title">Частые вопросы о&nbsp;фундаментах</h2>
    </header>
    <div class="faq__list">
      <details class="faq__item"><summary>Какой фундамент лучше для дома из газоблока?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>На плотных грунтах — ленточный, на слабых и пучинистых — монолитная плита. Решение принимаем по геологии участка и весу конкретного проекта, а не «по привычке».</p></details>
      <details class="faq__item"><summary>Можно ли строить без геологического исследования?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>Не рекомендуем: экономия на геологии до 50–70 тыс. ₽ оборачивается переделкой основания, которая стоит в разы дороже. Если исследования нет, закладываем максимальные для района параметры с запасом.</p></details>
      <details class="faq__item"><summary>Сколько стоит фундамент под ключ?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>Зависит от типа основания, площади и грунта. Расчёт делаем бесплатно по данным участка, итоговая цена фиксируется в договоре и не растёт в процессе.</p></details>
    </div>
  </div>
</section>

<section class="section section--sand">
  <div class="container pd-full" style="background: var(--pine);">
    <div>
      <b>Рассчитаем фундамент под ваш проект</b>
      <span>по данным геологии участка — с фиксированной ценой в договоре</span>
    </div>
    <a class="btn btn--terra" href="/#cta">Получить расчет <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>
  </div>
</section>

<section class="section tech-projects">
  <div class="container">
    <h2 class="section__title" style="font-size: clamp(22px, 3vw, 30px);">Типы фундаментов и технологии строительства</h2>
    <p style="margin: 12px 0 18px; line-height: 1.9;">
      <a class="pd-crosslinks-link" href="/fundament-plita" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Монолитная плита</a><a class="pd-crosslinks-link" href="/fundament-lenta" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Ленточный фундамент</a>
      <a class="pd-crosslinks-link" href="/fundament-svai" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Свайный фундамент</a>
      <a class="pd-crosslinks-link" href="/blog/zimnee-stroitelstvo" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Заливка фундамента зимой</a>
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
      "name": "Какой фундамент лучше для дома из газоблока?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "На плотных грунтах — ленточный, на слабых и пучинистых — монолитная плита. Решение принимаем по геологии участка и весу конкретного проекта."
      }
    },
    {
      "@type": "Question",
      "name": "Можно ли строить без геологического исследования?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Не рекомендуем: экономия на геологии оборачивается переделкой основания, которая стоит в разы дороже. Без исследования закладываем максимальные для района параметры с запасом."
      }
    },
    {
      "@type": "Question",
      "name": "Сколько стоит фундамент под ключ?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Зависит от типа основания, площади и грунта. Расчёт делаем бесплатно по данным участка, итоговая цена фиксируется в договоре."
      }
    }
  ]
}
</script>"""

STYLES = """  <style>
    .seo-text h2 { font-family: var(--font-display); font-weight: 600; font-size: clamp(20px, 2.4vw, 26px); line-height: 1.3; color: var(--heading); margin: 30px 0 12px; }
    .seo-text .media-band { margin: 4px 0 6px; border-radius: var(--radius); overflow: hidden; border: 1px solid var(--line); }
    .seo-text .media-band img { width: 100%; display: block; aspect-ratio: 16 / 9; object-fit: cover; }
  </style>"""


def build():
    src = os.path.join(ROOT, 'fundament-lenta.html')
    h = io.open(src, encoding='utf-8').read()

    # --- head: SEO-поля ---
    h = re.sub(r'<title>.*?</title>', '<title>' + TITLE + '</title>', h, count=1, flags=re.S)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="' + CANON + '">', h)
    h = re.sub(r'<meta name="keywords" content="[^"]*">',
               '<meta name="keywords" content="фундаменты под ключ, фундамент для дома, монолитная плита, ленточный фундамент, свайный фундамент, фундамент под баню, расчёт фундамента, фундамент в Москве и МО">', h, count=1)
    m = re.search(r'<meta name="description" content="[^"]*">', h)
    assert m, 'нет meta description'
    h = h[:m.start()] + '<meta name="description" content="' + DESC + '">' + h[m.end():]

    # --- Article JSON-LD удалить,og и BreadcrumbList собрать заново ---
    m = re.search(r'<script type="application/ld\+json">\{\s*"@context": "https://schema\.org",\s*"@type": "Article"(?:(?!</script>).)*?</script>\n?', h, re.S)
    assert m, 'Article JSON-LD не найден'
    h = h[:m.start()] + h[m.end():]
    m = re.search(r'  <meta name="author" content="[^"]*">\n', h)
    h = h[:m.start()] + h[m.end():]
    m = re.search(r'  <meta property="article:published_time" content="[^"]*">\n', h)
    h = h[:m.start()] + h[m.end():]
    m = re.search(r'  <meta property="article:modified_time" content="[^"]*">\n', h)
    h = h[:m.start()] + h[m.end():]

    # og-теги
    h = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + TITLE + '">', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + DESC + '">', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="' + CANON + '">', h)

    # BreadcrumbList: Главная -> Фундаменты (2 звена)
    start = h.index('{"@context": "https://schema.org", "@type": "BreadcrumbList"')
    end = h.index('</script>', start)
    crumb = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                        "itemListElement": [
                            {"@type": "ListItem", "position": 1, "name": "Главная", "item": BASE + '/'},
                            {"@type": "ListItem", "position": 2, "name": "Фундаменты", "item": CANON}]},
                       ensure_ascii=False)
    h = h[:start] + crumb + h[end:]

    # FAQPage JSON-LD
    m = re.search(r'<script type="application/ld\+json">\s*\{(?:(?!</script>).)*?"FAQPage"(?:(?!</script>).)*?</script>', h, re.S)
    assert m, 'FAQ JSON-LD не найден'
    h = h[:m.start()] + FAQ_JSONLD + h[m.end():]

    # локальные стили
    h = h.replace('      <!-- LocalBusiness (автогенерация) -->', STYLES + '\n      <!-- LocalBusiness (автогенерация) -->')

    # --- main: свежий контент ---
    start = h.index('<main class="tech-page">')
    end = h.index('</main>') + len('</main>')
    h = h[:start] + MAIN + h[end:]

    out = os.path.join(ROOT, 'fundamenty.html')
    io.open(out, 'w', encoding='utf-8', newline='\n').write(h)
    print('fundamenty.html создана,', os.path.getsize(out) // 1024, 'КБ')


if __name__ == '__main__':
    build()
