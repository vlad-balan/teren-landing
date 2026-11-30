# -*- coding: utf-8 -*-
"""
Создание раздела блога:
  - blog/zimnee-stroitelstvo.html — статья «Строительство зимой. ГОСТы, СНиПы,
    Технологии, Рекомендации» (шаблон — статьи технологий);
  - blog/index.html — индексный лист блога.
Пути переводятся в ../assets (страницы лежат на уровень глубже), ссылки —
в корневые (/projects, /bani).
Запуск: python tools/create-blog-zimnee.py
"""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://derevo-777.ru'

ARTICLE_META = {
    'title': 'Строительство зимой. ГОСТы, СНиПы, Технологии, Рекомендации | Династия Дерева',
    'h1': 'Строительство зимой: ГОСТы, СНиПы, технологии и&nbsp;рекомендации',
    'canonical': BASE + '/blog/zimnee-stroitelstvo',
    'description': 'Строительство зимой: заливка фундамента при минусе, зимний клей для газоблока, каркас и брус в мороз. ГОСТы и СП, технологии и рекомендации инженера с опытом 11+ лет.',
    'keywords': 'строительство зимой, строительство дома зимой, заливка фундамента зимой, зимнее строительство, фундамент зимой при какой температуре, кладка газоблока зимой, зимний клей для газоблока, противоморозные добавки в бетон, каркасный дом зимой, строительство зимой плюсы и минусы, зимнее бетонирование СП',
    'published': '2026-11-25T10:00:00+03:00',
    'modified': '2026-11-25T10:00:00+03:00',
    'og_image': BASE + '/images/blog/zimnee-stroitelstvo/cover.webp',
}

ARTICLE_MAIN = """<main class="tech-page">

<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Хлебные крошки">
      <a href="/">Главная</a>
      <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg>
      <a href="/blog">Блог</a>
      <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg>
      <span>Строительство зимой</span>
    </nav>
    <h1 class="section__title">Строительство зимой: ГОСТы, СНиПы, технологии и&nbsp;рекомендации</h1>
    <p class="section__lead">Можно ли заливать фундамент при минусовой температуре, как класть газоблок в мороз и почему брус и каркас зимой строить даже выгоднее. Разбираем нормативы и реальную практику — без мифов.</p>
  </div>
</section>

<section class="section" style="padding-top: clamp(28px, 4vw, 48px);">
  <div class="container seo-text">
    <div class="media-band"><img src="../images/blog/zimnee-stroitelstvo/cover.webp" alt="Заливка ленточного фундамента в опалубке зимой" loading="lazy"></div>
    <p>Строительство зимой перестало быть авантюрой давно: нормативы прямо разрешают бетонные и монтажные работы при отрицательных температурах — при условии соблюдения технологий. Разбираем, что можно строить в холодные месяцы без ограничений, что требует специальных решений, а что честно лучше отложить до тепла.</p>

    <h2>Можно ли строить зимой: что говорят ГОСТы и&nbsp;СП</h2>
    <p>Прямого запрета на зимнее строительство в нормативах нет — есть требования к технологиям. Ключевые документы, на которые опирается подрядчик:</p>
    <ul class="pd-features">
      <li>СП 70.13330.2012 «Несущие и ограждающие конструкции» — раздел о работах при отрицательных температурах: зимнее бетонирование, кладка, монтаж;</li>
      <li>ГОСТ 10060-2012 «Бетоны. Методы определения морозостойкости» — как маркируется и проверяется морозостойкость бетона (F100, F200 и выше);</li>
      <li>СП 22.13330 «Основания зданий и сооружений» — работа с мёрзлыми грунтами и опирание фундаментов;</li>
      <li>Пособие к СНиП 3.03.01-87 — практические методы зимнего бетонирования: способ «термос», противоморозные добавки, электропрогрев.</li>
    </ul>
    <p>Ключевая мысль всех документов одинакова: зимой строят не «наперекор морозу», а по адаптированной технологии. Ошибка возникает не от низкой температуры как таковой, а от её игнорирования — когда летний регламент переносят на зимний объект один в один.</p>

    <h2>Заливка фундамента зимой: добавки, прогрев, «термос»</h2>
    <p>Главная зимняя задача — защитить бетон в первые дни набора прочности. При замерзании вода в смеси превращается в лёд, гидратация цемента останавливается, а кристаллы льда рвут структуру бетона — прочность падает необратимо. Поэтому заливка фундамента зимой ведётся по одному из трёх регламентов:</p>
    <ul class="pd-features">
      <li>Противоморозные добавки (нитрит натрия, формиат кальция, поташ) — смесь набирает прочность при температуре до −15…−25 °C;</li>
      <li>Способ «термоса» — утеплённая опалубка и укрытие конструкции: тепло экзотермической реакции цемента поддерживает набор прочности;</li>
      <li>Искусственный прогрев — греющие кабели, термоматы или «тепляки» с тепловыми пушками: бетон дозревает при +20 °C даже в сильный мороз.</li>
    </ul>
    <p>Зимняя заливка требует и дисциплины при приёмке смеси: миксер приезжает с тёплым бетоном (марка не ниже М300 для лент и плит), опалубка очищена от снега и наледи, арматура прогрета. Монолитная плита с тёплыми полами (УШП) зимой — отдельная история: стяжку греют теми же тёплыми полами, включёнными в режиме прогрева.</p>
    <div class="tech__note"><b>Важно понимать:</b> зимний бетон требует добавок и/или прогрева — это добавляет к стоимости фундамента ориентировочно 10–15 %. Экономия на этих мерах приводит к разрушению конструкции и повторной заливке, то есть к убытку, в разы превышающему «экономию». Способ зимнего бетонирования подтверждается расчётом, а не «так всегда делаем».</div>

    <h2>Газоблок и керамоблок зимой: зимний клей решает</h2>
    <div class="media-band"><img src="../images/blog/zimnee-stroitelstvo/kladka.webp" alt="Кладка стен из газоблока на строительной площадке" loading="lazy"></div>
    <p>Кладка газоблока зимой — отработанная практика. Производители выпускают зимние клеевые смеси с противоморозными компонентами, которые набирают прочность при температуре до −10…−15 °C (точное значение — по паспорту смеси). Требования технологии простые: мешки хранить в отапливаемом помещении, затворять смесь подогретой водой, а шов держать 2–3 мм — тонкий клеевой шов не создаёт «мостиков холода» и схватывается быстрее толстого раствора.</p>
    <p>Армопояс над стенами — монолитный бетон, поэтому зимой его заливают с теми же добавками и прогревом, что и фундамент. Перемычки из U-блоков — по той же схеме. Керамоблок зимой ведут аналогично: зимний раствор для тёплой керамики выпускают те же бренды, что и летний.</p>

    <h2>Дерево и каркас зимой: технологии, которые любят минус</h2>
    <div class="media-band"><img src="../images/blog/zimnee-stroitelstvo/karkas.webp" alt="Каркасный дом зимой — монтаж каркаса по снегу" loading="lazy"></div>
    <p>Для деревянных технологий зима — не препятствие, а естественная среда. Зимняя заготовка древесины традиционно считается лучшей: сокодвижение остановлено, влажность ствола ниже, растрескивание меньше. Клееный брус и сухая доска камерной сушки делают этот фактор вторичным — влажность материала задаёт завод (12 ± 2 %), и она не зависит от сезона сборки.</p>
    <p>Каркасный дом зимой собирают штатно: каркасные работы, ветрозащита и пароизоляция — не «мокрые» процессы, минус им не страшен. После монтажа крыши контур закрывают, и дальше бригада работает в тепле: черновые и чистовые отделочные процессы идут при комнатной температуре — это даже комфортнее летней жары.</p>

    <h2>Кровля и «мокрые» процессы: где зима действительно ограничивает</h2>
    <p>Металлочерепица, профлист и фальц монтируются при любой отрицательной температуре — металл indifferent к морозу. Ограничения начинаются там, где в технологии есть вода или клеевой слой:</p>
    <table class="seo-table">
      <thead>
        <tr><th>Технология</th><th>Зимой</th><th>Летом</th></tr>
      </thead>
      <tbody>
        <tr><td>Фундамент (монолитный бетон)</td><td>Прогрев или противоморозные добавки, <b>+10–15 % к смете</b></td><td>Стандартная технология</td></tr>
        <tr><td>Кладка газоблока, керамоблока</td><td>Зимний клей, <b>до −15 °C</b></td><td>Обычный клей</td></tr>
        <tr><td>Клееный брус, каркас</td><td>Монтаж без ограничений до −15 °C</td><td>Монтаж без ограничений</td></tr>
        <tr><td>Металлочерепица, профлист</td><td>Без ограничений</td><td>Без ограничений</td></tr>
        <tr><td>Мягкая черепица</td><td>Тепляк или перенос на весну</td><td>Свободный монтаж</td></tr>
        <tr><td>Штукатурка, мокрая отделка</td><td>Тепляк или перенос</td><td>Свободно</td></tr>
      </tbody>
    </table>
    <p>Отдельно про мягкую черепицу: её самоклеящийся слой активируется при +5…+25 °C, поэтому зимой нижний ряд и ендовы прогревают строительным феном либо честно выносят монтаж на тёплый сезон. Недобросовестная укладка гонта на промёрзшее основание «и так сойдёт» всплывает весной: гонты сползут, а гарантия на такой монтаж не распространяется.</p>

    <h2>Почему зимой строить выгодно</h2>
    <ul class="pd-features">
      <li>Цены и очередь: в несезон бригады свободны — старт сразу после договора, а не «через три месяца»;</li>
      <li>Промёрзший грунт: дорога для техники не разбивается, подъезд к пятну застройки проще и чище;</li>
      <li>График: фундамент и короб зимой, усадка и чистовая отделка летом, заселение к осени;</li>
      <li>Проверка проектом: узлы, рассчитанные на мороз и снеговую нагрузку, зимой проверяются самой действительностью.</li>
    </ul>
    <p>Итого: строительство дома зимой — это не про «потерпеть ради скидки», а про планирование. Технологические ограничения известны заранее, закладываются в смету и график и при грамотном управлении дают более быстрый и предсказуемый результат, чем старт в высокий сезон.</p>
  </div>
</section>

<section class="section section--sand">
  <div class="container">
    <header class="section__head">
      <p class="section__eyebrow">Вопросы и ответы</p>
      <h2 class="section__title">Частые вопросы о зимнем строительстве</h2>
    </header>
    <div class="faq__list">
      <details class="faq__item"><summary>При какой температуре можно заливать фундамент зимой?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>С противоморозными добавками — до −15 °C, с электропрогревом — до −25 °C и ниже. Способ выбирает инженер по марке бетона и массиву конструкции. Заливать бетон на морозе без этих мер нельзя: вода замёрзнет до набора прочности, и фундамент придётся переделывать.</p></details>
      <details class="faq__item"><summary>Можно ли класть газоблок зимой?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>Да — на зимний клей с противоморозными добавками, при температуре до −10…−15 °C по паспорту смеси. Шов держат 2–3 мм, мешки хранят в тепле, воду для замеса подогревают. Армопояс зимой заливают с прогревом, как любой монолитный бетон.</p></details>
      <details class="faq__item"><summary>Правда ли, что зимой строительство дешевле?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>Работы в несезон дешевле на 10–15 %, а бригады доступны сразу. Часть зимних операций — прогрев бетона, зимний клей — стоит дороже, но в итоге смета обычно всё равно ниже летней, а главный выигрыш — в сроках старта.</p></details>
      <details class="faq__item"><summary>Что зимой строить нельзя?<svg class="icon" aria-hidden="true"><use href="#i-chevron"/></svg></summary><p>«Мокрые» процессы без тепляка: штукатурку и стяжки по морозу, мягкую черепицу без прогрева основания, покраску при конденсате. Эти работы переносят на весну либо закрывают контур и греют — решение фиксируется в графике работ.</p></details>
    </div>
  </div>
</section>

<section class="section" style="padding: 0 0 clamp(40px, 5vw, 64px);">
  <div class="container">
    <div class="article-author">
      <div class="article-author__avatar" aria-hidden="true">ВБ</div>
      <div>
        <p class="article-author__role">автор статьи</p>
        <p class="article-author__name">Владислав Балан</p>
        <p class="article-author__bio">Инженер-технолог, один из ведущих специалистов «Династии Дерева». Опыт работы в области строительства и производства более 11 лет.</p>
      </div>
    </div>
  </div>
</section>

<section class="section section--sand">
  <div class="container pd-full" style="background: var(--pine);">
    <div>
      <b>Построим зимой — по летним технологиям</b>
      <span>фундамент с прогревом, зимняя кладка и каркас — смета и график за 3 дня</span>
    </div>
    <a class="btn btn--terra" href="/#cta">Получить расчет <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>
  </div>
</section>

<section class="section tech-projects">
  <div class="container">
    <h2 class="section__title" style="font-size: clamp(22px, 3vw, 30px);">Технологии, о которых мы пишем</h2>
    <p style="margin: 12px 0 18px; line-height: 1.9;">
      <a class="pd-crosslinks-link" href="/gazoblok" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Газоблок</a><a class="pd-crosslinks-link" href="/keramoblok" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Керамоблок</a>
      <a class="pd-crosslinks-link" href="/brus" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Клееный брус</a>
      <a class="pd-crosslinks-link" href="/karkas" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Каркас</a>
      <a class="pd-crosslinks-link" href="/fundament-plita" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Монолитная плита</a>
      <a class="pd-crosslinks-link" href="/fundament-lenta" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Ленточный фундамент</a>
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
      "name": "При какой температуре можно заливать фундамент зимой?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "С противоморозными добавками — до −15 °C, с электропрогревом — до −25 °C и ниже. Способ выбирает инженер по марке бетона и массиву конструкции. Заливать бетон на морозе без этих мер нельзя: вода замёрзнет до набора прочности."
      }
    },
    {
      "@type": "Question",
      "name": "Можно ли класть газоблок зимой?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Да — на зимний клей с противоморозными добавками при температуре до −10…−15 °C по паспорту смеси. Шов держат 2–3 мм, мешки хранят в тепле, воду для замеса подогревают. Армопояс заливают с прогревом."
      }
    },
    {
      "@type": "Question",
      "name": "Правда ли, что зимой строительство дешевле?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Работы в несезон дешевле на 10–15 %, бригады доступны сразу. Прогрев бетона и зимний клей стоят дороже, но итоговая смета обычно ниже летней, а главный выигрыш — в сроках старта."
      }
    },
    {
      "@type": "Question",
      "name": "Что зимой строить нельзя?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "«Мокрые» процессы без тепляка: штукатурку и стяжки по морозу, мягкую черепицу без прогрева основания. Эти работы переносят на весну либо закрывают контур и греют."
      }
    }
  ]
}
</script>"""

STYLES_BLOCK = """  <style>
    .seo-text h2 { font-family: var(--font-display); font-weight: 600; font-size: clamp(20px, 2.4vw, 26px); line-height: 1.3; color: var(--heading); margin: 30px 0 12px; }
    .seo-text .media-band { margin: 4px 0 6px; border-radius: var(--radius); overflow: hidden; border: 1px solid var(--line); }
    .seo-text .media-band img { width: 100%; display: block; aspect-ratio: 16 / 9; object-fit: cover; }
    .seo-table { width: 100%; border-collapse: collapse; margin: 16px 0 10px; font-size: 15px; }
    .seo-table th, .seo-table td { padding: 10px 12px 10px 0; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
    .seo-table th { font-size: 11.5px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--muted); }
    .seo-table td b { color: var(--heading); }
  </style>"""


def read(p):
    return io.open(os.path.join(ROOT, p), encoding='utf-8').read()


def write(p, s):
    io.open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='\n').write(s)


def replace_faq_block(h, new_block):
    m = re.search(r'  <script type="application/ld\+json">\s*\{(?:(?!</script>).)*?"FAQPage"(?:(?!</script>).)*?</script>', h, re.S)
    assert m, 'FAQ JSON-LD not found'
    return h[:m.start()] + new_block + h[m.end():]


def build_article():
    h = read('fundament-lenta.html')
    M = ARTICLE_META

    # --- head: SEO-поля ---
    h = h.replace('<title>Ленточный фундамент под ключ — цена, этапы | Династия Дерева</title>',
                  '<title>' + M['title'] + '</title>')
    h = h.replace('<link rel="canonical" href="https://derevo-777.ru/fundament-lenta">',
                  '<link rel="canonical" href="' + M['canonical'] + '">')
    m = re.search(r'<meta name="keywords" content="[^"]*">', h)
    assert m, 'keywords not found'
    h = h[:m.start()] + '<meta name="keywords" content="' + M['keywords'] + '">' + h[m.end():]
    m = re.search(r'<meta name="description" content="[^"]*">', h)
    assert m, 'description not found'
    h = h[:m.start()] + '<meta name="description" content="' + M['description'] + '">' + h[m.end():]

    # --- Article JSON-LD: headline, description, даты, URL ---
    h = h.replace('"headline": "Ленточный фундамент для дома под ключ в Москве и МО"',
                  '"headline": "Строительство зимой. ГОСТы, СНиПы, Технологии, Рекомендации"')
    h = h.replace('"datePublished": "2026-11-19T10:00:00+03:00"', '"datePublished": "' + M['published'] + '"')
    h = h.replace('"dateModified": "2026-11-22T10:00:00+03:00"', '"dateModified": "' + M['modified'] + '"')
    h = h.replace('"datePublished": "2026-11-19T10:00:00+03:00"', '"datePublished": "' + M['published'] + '"')
    h = h.replace('"mainEntityOfPage": "https://derevo-777.ru/fundament-lenta"',
                  '"mainEntityOfPage": "' + M['canonical'] + '"')
    # description в Article JSON-LD (первая копия после headline) — заменим поиском блока Article
    m = re.search(r'<script type="application/ld\+json">\{\s*"@context": "https://schema\.org",\s*"@type": "Article"(?:(?!</script>).)*?</script>', h, re.S)
    assert m, 'Article JSON-LD not found'
    block = m.group(0)
    new_block = block.replace('"description": "Ленточный фундамент для дома и бани под ключ в Москве и МО: расчёт, армирование и заливка по нормам СП, ресурс 100+ лет. Фиксированная цена — смета за 3 дня."',
                              '"description": "' + M['description'] + '"')
    new_block = new_block.replace('"image": "https://derevo-777.ru/assets/img/og-cover.jpg"',
                                  '"image": "' + M['og_image'] + '"')
    h = h[:m.start()] + new_block + h[m.end():]

    # мета даты
    h = h.replace('<meta property="article:published_time" content="2026-11-19T10:00:00+03:00">',
                  '<meta property="article:published_time" content="' + M['published'] + '">')
    h = h.replace('<meta property="article:modified_time" content="2026-11-22T10:00:00+03:00">',
                  '<meta property="article:modified_time" content="' + M['modified'] + '">')

    # --- BreadcrumbList ---
    start = h.index('{"@context": "https://schema.org", "@type": "BreadcrumbList"')
    end = h.index('</script>', start)
    crumb = '{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Главная", "item": "https://derevo-777.ru/"}, {"@type": "ListItem", "position": 2, "name": "Блог", "item": "https://derevo-777.ru/blog"}, {"@type": "ListItem", "position": 3, "name": "Строительство зимой"}]}'
    h = h[:start] + crumb + h[end:]

    # --- og-теги ---
    h = re.sub(r'<meta property="og:title" content="[^"]*">',
               '<meta property="og:title" content="Строительство зимой. ГОСТы, СНиПы, Технологии, Рекомендации | Династия Дерева">', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">',
               '<meta property="og:description" content="' + M['description'] + '">', h)
    h = h.replace('<meta property="og:url" content="https://derevo-777.ru/fundament-lenta">',
                  '<meta property="og:url" content="' + M['canonical'] + '">')
    h = re.sub(r'<meta property="og:image" content="[^"]*">',
               '<meta property="og:image" content="' + M['og_image'] + '">', h)

    # --- FAQPage JSON-LD ---
    h = replace_faq_block(h, FAQ_JSONLD)

    # --- локальные стили блога (перед LocalBusiness) ---
    h = h.replace('      <!-- LocalBusiness (автогенерация) -->', STYLES_BLOCK + '\n      <!-- LocalBusiness (автогенерация) -->')

    # --- main: свежий контент ---
    start = h.index('<main class="tech-page">')
    end = h.index('</main>') + len('</main>')
    h = h[:start] + ARTICLE_MAIN + h[end:]

    # --- пути для /blog/ ---
    h = h.replace('src="assets/', 'src="../assets/').replace('href="assets/', 'href="../assets/')
    h = h.replace('href="projects"', 'href="/projects"').replace('href="bani"', 'href="/bani"')

    write('blog/zimnee-stroitelstvo.html', h)
    print('blog/zimnee-stroitelstvo.html создана,', len(h) // 1024, 'КБ')


INDEX_MAIN = """<main class="tech-page">

<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Хлебные крошки">
      <a href="/">Главная</a>
      <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg>
      <span>Блог</span>
    </nav>
    <h1 class="section__title">Блог о&nbsp;строительстве: технологии, нормативы, практика</h1>
    <p class="section__lead">Пишем о том, что знаем по делу: зимнее строительство, фундаменты, материалы и технологии — с ГОСТами и СП в руках и с реальных строек.</p>
  </div>
</section>

<section class="section" style="padding-top: clamp(28px, 4vw, 48px);">
  <div class="container">
    <div class="projects__grid">
<article class="proj-card reveal is-visible">
        <a class="proj-card__media proj-card__media--img" href="/blog/zimnee-stroitelstvo">
          <img src="../images/blog/zimnee-stroitelstvo/cover.webp" alt="Строительство зимой — фундамент в опалубке по снегу" loading="lazy">
        </a>
        <div class="proj-card__body">
          <div class="proj-card__tags"><span>Зимнее строительство</span><span>Нормативы</span></div>
          <h3>Строительство зимой. ГОСТы, СНиПы, Технологии, Рекомендации</h3>
          <ul class="proj-card__specs">
            <li>Заливка фундамента при минусе</li>
            <li>Зимний клей для газоблока</li>
            <li>Каркас и брус в мороз</li>
          </ul>
          <div class="proj-card__foot">
            <p class="proj-card__price">Автор — инженер-технолог<b>11+ лет опыта</b></p>
            <a class="link-btn" href="/blog/zimnee-stroitelstvo">Читать статью <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>
          </div>
        </div>
      </article>
    </div>
  </div>
</section>

<section class="section section--sand">
  <div class="container pd-full" style="background: var(--pine);">
    <div>
      <b>Вопрос о технологии, которого нет в блоге?</b>
      <span>напишите нам — ответим в статье или напрямую инженером</span>
    </div>
    <a class="btn btn--terra" href="/#cta">Задать вопрос <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>
  </div>
</section>

</main>"""


def build_index():
    h = read('fundament-lenta.html')
    M = ARTICLE_META

    h = h.replace('<title>Ленточный фундамент под ключ — цена, этапы | Династия Дерева</title>',
                  '<title>Блог о строительстве — технологии, ГОСТы и практика | Династия Дерева</title>')
    h = h.replace('<link rel="canonical" href="https://derevo-777.ru/fundament-lenta">',
                  '<link rel="canonical" href="' + BASE + '/blog">')
    m = re.search(r'<meta name="keywords" content="[^"]*">', h)
    h = h[:m.start()] + '<meta name="keywords" content="блог о строительстве, строительство зимой, технологии строительства, заливка фундамента зимой, зимнее строительство">' + h[m.end():]
    m = re.search(r'<meta name="description" content="[^"]*">', h)
    h = h[:m.start()] + '<meta name="description" content="Блог «Династии Дерева» о строительстве: зимнее строительство, фундаменты, газоблок и каркас — с нормативами и практикой инженеров с опытом 11+ лет.">' + h[m.end():]

    # удалить Article и даты автора, FAQ, Breadcrumb — индекс не статья
    m = re.search(r'<script type="application/ld\+json">\{\s*"@context": "https://schema\.org",\s*"@type": "Article"(?:(?!</script>).)*?</script>\n?', h, re.S)
    assert m, 'Article block not found'
    h = h[:m.start()] + h[m.end():]
    m = re.search(r'  <meta name="author" content="[^"]*">\n', h)
    h = h[:m.start()] + h[m.end():]
    m = re.search(r'  <meta property="article:published_time" content="[^"]*">\n', h)
    h = h[:m.start()] + h[m.end():]
    m = re.search(r'  <meta property="article:modified_time" content="[^"]*">\n', h)
    h = h[:m.start()] + h[m.end():]
    h = replace_faq_block(h, '')
    start = h.index('{"@context": "https://schema.org", "@type": "BreadcrumbList"')
    end = h.index('</script>', start)
    crumb = '{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Главная", "item": "https://derevo-777.ru/"}, {"@type": "ListItem", "position": 2, "name": "Блог"}]}'
    h = h[:start] + crumb + h[end:]
    h = re.sub(r'<meta property="og:title" content="[^"]*">',
               '<meta property="og:title" content="Блог о строительстве | Династия Дерева">', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">',
               '<meta property="og:description" content="Технологии, нормативы и практика строительства от инженеров «Династии Дерева».">', h)
    h = h.replace('<meta property="og:url" content="https://derevo-777.ru/fundament-lenta">',
                  '<meta property="og:url" content="' + BASE + '/blog">')
    h = re.sub(r'<meta property="og:image" content="[^"]*">',
               '<meta property="og:image" content="' + M['og_image'] + '">', h)

    start = h.index('<main class="tech-page">')
    end = h.index('</main>') + len('</main>')
    h = h[:start] + INDEX_MAIN + h[end:]

    h = h.replace('src="assets/', 'src="../assets/').replace('href="assets/', 'href="../assets/')
    h = h.replace('href="projects"', 'href="/projects"').replace('href="bani"', 'href="/bani"')

    write('blog/index.html', h)
    print('blog/index.html создана,', len(h) // 1024, 'КБ')


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'blog'), exist_ok=True)
    build_article()
    build_index()
