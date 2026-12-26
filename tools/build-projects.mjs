/**
 * Сборка SEO-страниц проектов.
 *
 * Что делает:
 *  - projects/<id>.html — статическая страница каждого проекта
 *    (полный HTML без клиентского рендера, уникальные title/description,
 *    canonical, Open Graph, JSON-LD);
 *  - sitemap.xml со всеми страницами;
 *  - robots.txt (закрывает /server, ссылается на карту сайта).
 *
 * Запуск из корня проекта:
 *    node tools/build-projects.mjs [базовыйURL]
 * По умолчанию база http://localhost:3000.
 * При деплое перегенерируйте с реальным доменом:
 *    node tools/build-projects.mjs https://teren-stroy.ru
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { writeIfChanged } from './_write.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
/* Боевой домен по умолчанию; переопределить можно аргументом или BASE_URL */
const BASE = (process.argv[2] || process.env.BASE_URL || 'https://derevo-777.ru').replace(/\/+$/, '');

/* projects-data.js — браузерный скрипт (window.TEREM_PROJECTS=...),
   подсовываем глобальный window и читаем данные */
globalThis.window = globalThis;
await import(pathToFileURL(path.join(ROOT, 'assets/js/projects-data.js')).href);
await import(pathToFileURL(path.join(ROOT, 'assets/js/projects-data-2.js')).href);
const DATA = globalThis.TEREM_PROJECTS;

if (!DATA || !DATA.length) {
  console.error('Не найдены данные проектов в assets/js/projects-data.js');
  process.exit(1);
}

const tplPath = path.join(ROOT, 'projects.html');
let tpl = fs.readFileSync(tplPath, 'utf8');

function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/* Карточки каталога: ширина обложки по CSS-сетке (3/2/1 колонки) и уменьшенные копии
   cover-480.webp / cover-800.webp из tools/gen-cover-variants.py. Исходный cover.webp
   перечисляется тоже: браузер не подставит src сам, и самые плотные экраны остались бы
   на копии 800 px. */
const CARD_SIZES = '(max-width: 640px) calc(100vw - 32px), (max-width: 980px) calc((100vw - 70px) / 2), (max-width: 1220px) calc((100vw - 92px) / 3), 376px';
function webpWidth(file) {
  return webpSize(file).w;
}
/* размеры из заголовка WebP (VP8 / VP8L / VP8X): width/height у img резервируют
   место под картинку до её загрузки — без них блок прыгает (CLS) */
function webpSize(file) {
  const b = fs.readFileSync(path.join(ROOT, file));
  const fmt = b.toString('ascii', 12, 16);
  if (fmt === 'VP8 ') return { w: b.readUInt16LE(26) & 0x3fff, h: b.readUInt16LE(28) & 0x3fff };
  if (fmt === 'VP8L') { const v = b.readUInt32LE(21); return { w: 1 + (v & 0x3fff), h: 1 + ((v >>> 14) & 0x3fff) }; }
  return {
    w: 1 + (b[24] | (b[25] << 8) | (b[26] << 16)),
    h: 1 + (b[27] | (b[28] << 8) | (b[29] << 16)),
  };
}
function imgDims(file) {
  const s = webpSize(file);
  return ` width="${s.w}" height="${s.h}"`;
}
function cardSrcset(cover, prefix = '') {
  const base = cover.replace(/\.webp$/, '');
  return `${prefix}${base}-480.webp 480w, ${prefix}${base}-800.webp 800w, ${prefix}${cover} ${webpWidth(cover)}w`;
}
function sheetUrl(p, n) {
  /* отдельные PDF на листы — прямая ссылка; единый PDF — якорь на страницу */
  if (p.pdfMode === 'single') return '/' + encodeURI(p.pdfFull) + '#page=' + n;
  return '/' + encodeURI(p.pdfBase + p.pdfPattern.replace('{n}', n));
}
function sheetLabel(p) {
  return p.pdfMode === 'single' ? 'Стр.' : 'Лист';
}
function fullUrl(p) {
  return '/' + encodeURI(p.pdfFull);
}

fs.mkdirSync(path.join(ROOT, 'projects'), { recursive: true });
const urls = [BASE + '/', BASE + '/projects'];
let changed = 0; /* сколько файлов реально записано */

/* Перелинковка: технология и фундамент проекта по тегам и фактам */
const TECH_MATCH = [
  [/керамоблок/i, { page: 'keramoblok', text: 'строительство из керамоблока' }],
  [/газоблок/i, { page: 'gazoblok', text: 'строительство из газоблока' }],
  [/клееный брус|из бруса/i, { page: 'brus', text: 'строительство из бруса' }],
  [/каркас/i, { page: 'karkas', text: 'каркасная технология строительства' }],
];
const FOUND_MATCH = [
  [/плит/i, { page: 'fundament-plita', text: 'технология монолитной плиты' }],
  [/лент/i, { page: 'fundament-lenta', text: 'ленточный фундамент' }],
  [/свай|сваи/i, { page: 'fundament-svai', text: 'свайный фундамент' }],
];

for (const p of DATA) {
  /* --- контекстные ссылки: технология + фундамент --- */
  const wallText = (p.facts || []).filter(f => /стен|каркас|брус/i.test(f.label)).map(f => f.value).join(' ') + ' ' + (p.tags || []).join(' ');
  const tech = TECH_MATCH.find(([re]) => re.test(wallText));
  const foundFact = (p.facts || []).find(f => /фундамент/i.test(f.label));
  const found = foundFact ? FOUND_MATCH.find(([re]) => re.test(foundFact.value)) : null;
  const crossParts = [];
  if (tech) crossParts.push(`<a href="/${tech[1].page}">${tech[1].text}</a>`);
  if (found) crossParts.push(`<a href="/${found[1].page}">${found[1].text}</a>`);
  const crossLinks = crossParts.length
    ? `<p class="pd-crosslinks">Подробно о решениях этого проекта: ${crossParts.join(' · ')}.</p>`
    : '';

  /* --- похожие проекты той же категории (до 3 шт., с ценой в приоритете) --- */
  const sameType = DATA.filter(o => o.id !== p.id && o.type === p.type);
  const withPrice = sameType.filter(o => o.price);
  const ordered = withPrice.concat(sameType.filter(o => !o.price));
  const startIdx = Math.max(0, DATA.findIndex(o => o.id === p.id) - 1);
  const rel = [];
  for (let i = 0; i < ordered.length && rel.length < 3; i++) rel.push(ordered[(startIdx + i) % ordered.length]);
  const relatedBlock = rel.length ? `
<section class="section">
  <div class="container">
    <header class="section__head">
      <p class="section__eyebrow">Похожие проекты</p>
      <h2 class="section__title">Смотрите также</h2>
    </header>
    <div class="projects__grid">
${rel.map((o) => `      <article class="proj-card reveal">
        <a class="proj-card__media proj-card__media--img" href="${o.id}">
          <img src="/${o.cover}" srcset="${cardSrcset(o.cover, '/')}" sizes="${CARD_SIZES}"${imgDims(o.cover)} alt="${esc(o.shortTitle)}" loading="lazy">
        </a>
        <div class="proj-card__body">
          <div class="proj-card__tags">${(o.tags || []).slice(0, 2).map((t) => `<span>${esc(t)}</span>`).join('')}</div>
          <h3>${esc(o.shortTitle)}</h3>
          <div class="proj-card__foot">
            ${o.price ? `<p class="proj-card__price">${o.priceLabel || 'Строительство под ключ'}<b>${esc(o.price)}</b></p>` : ''}
            <a class="link-btn" href="${o.id}">Смотреть проект <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>
          </div>
        </div>
      </article>`).join('\n')}
    </div>
  </div>
</section>
` : '';

  /* состав цены: после «Отдельно просчитываются:» идёт то, что в сумму не входит */
  let [incl, excl] = String(p.priceIncludes || '').replace(/\.+\s*$/, '').split('. Отдельно просчитываются: ');
  excl = excl ? excl.replace(/\.+\s*$/, '') : '';

  const main = `
<main>

<section class="page-hero">
  <div class="container">
    <nav class="breadcrumbs" aria-label="Хлебные крошки">
      <a href="../">Главная</a>
      <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg>
      <a href="../projects">Каталог проектов</a>
      <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg>
      <span>${esc(p.shortTitle)}</span>
    </nav>
  </div>
</section>

<section class="section" style="padding-top: clamp(28px, 4vw, 48px);" id="project-root">
  <div class="container">
    <div class="pd-hero">
      <div class="pd-cover">
        <img src="/${p.cover}"${imgDims(p.cover)} alt="${esc(p.title)} — визуализация">
      </div>
      <div class="pd-info">
        <div class="pd-tags">${p.tags.map((t) => `<span>${esc(t)}</span>`).join('')}</div>
        <h1>${esc(p.title)}</h1>
        <div class="pd-facts">${p.facts.map((f) => `<div class="pd-fact"><span>${esc(f.label)}</span><b>${esc(f.value)}</b></div>`).join('')}</div>
        ${p.price ? `<div class="pd-price-line">${p.priceLabel || 'Строительство под ключ'} — <b>${esc(p.price)}</b></div>` : ''}
      </div>
    </div>
    <p class="pd-desc">${esc(p.description)}</p>
    <ul class="pd-features">${p.features.map((f) => `<li><svg class="icon" aria-hidden="true"><use href="#i-check"/></svg>${esc(f)}</li>`).join('')}</ul>
    ${crossLinks}
  </div>
</section>

<section class="section section--sand">
  <div class="container">
    <header class="section__head">
      <p class="section__eyebrow">Визуализации и чертежи</p>
      <h2 class="section__title">${p.pdfMode ? 'Кликните по листу, чтобы открыть его в&nbsp;PDF' : 'Фотографии проекта'}</h2>
    </header>
    <div class="pgal">
      ${p.gallery.map((g) => `
      <a class="pgal__item" href="/${g.src}">
        <img src="/${g.src}"${imgDims(g.src)} alt="${esc(p.shortTitle)} — ${esc(g.caption)}" loading="lazy">
        <span class="pgal__cap"><svg class="icon" aria-hidden="true"><use href="#i-doc"/></svg>${esc(g.caption)}</span>
      </a>`).join('')}
    </div>
  </div>
</section>

${relatedBlock}
<section class="section section--sand">
  <div class="container" style="text-align: center; max-width: 720px;">
    <h2 class="section__title">Хотите такой проект на своём участке?</h2>
    <p class="section__lead" style="margin-bottom: 26px;">Адаптируем под ваши размеры и задачи, рассчитаем смету и построим по этому проекту под ключ.</p>
    ${p.price ? `
    <div class="pd-price">
      <span>${p.priceLabel || 'Строительство по этому проекту'}</span>
      <b>${esc(p.price)}</b>
    </div>
    <p class="pd-price-note">В расчёте учтены: ${esc(incl)}.</p>${excl ? `
    <p class="pd-price-note pd-price-note--excl"><b>Отдельно просчитываются:</b> ${esc(excl)}.</p>` : ''}` : ''}
    <button class="btn btn--yellow" type="button" style="margin-top: 26px;" data-modal="modal-callback" data-subject="${esc(p.title)}">Получить расчет по проекту</button>
  </div>
</section>

</main>

<style>
.pgal__item { cursor: zoom-in; }
.lightbox { position: fixed; inset: 0; z-index: 120; background: rgba(24, 20, 14, .88); display: grid; place-items: center; cursor: zoom-out; padding: 24px; }
.lightbox img { max-width: min(1100px, 94vw); max-height: 88vh; border-radius: 12px; box-shadow: 0 30px 80px rgba(0, 0, 0, .55); }
</style>
<script>
document.addEventListener('click', function (e) {
  const a = e.target.closest('a.pgal__item');
  if (!a) return;
  e.preventDefault();
  const lb = document.createElement('div');
  lb.className = 'lightbox';
  const img = document.createElement('img');
  img.src = a.getAttribute('href');
  img.alt = '';
  lb.appendChild(img);
  lb.addEventListener('click', function () { lb.remove(); });
  document.addEventListener('keydown', function onKey(ev) {
    if (ev.key === 'Escape') { lb.remove(); document.removeEventListener('keydown', onKey); }
  });
  document.body.appendChild(lb);
});
</script>
`;

  /* seoDescription — вручную написанный сниппет (до 160 символов); без него — обрезка описания */
  const desc = p.seoDescription || p.description.slice(0, 155).trim() + '…';
  const canonical = `${BASE}/projects/${p.id}`;

  /* Ключевые слова: название, тип, теги, габариты + общие фразы (10–20 шт.) */
  const plural = { 'Дом': 'дома', 'Баня': 'бани', 'Беседка': 'беседки', 'Гараж': 'гаражи', 'Навес': 'навесы', 'Барбекю комплекс': 'барбекю-комплексы' };
  const gen = { 'Дом': 'дома', 'Баня': 'бани', 'Беседка': 'беседки', 'Гараж': 'гаража', 'Навес': 'навеса', 'Барбекю комплекс': 'барбекю-комплекса' };
  const acc = { 'Дом': 'дом', 'Баня': 'баню', 'Беседка': 'беседку', 'Гараж': 'гараж', 'Навес': 'навес', 'Барбекю комплекс': 'барбекю-комплекс' };
  const low = p.type.toLowerCase();
  const dims = (p.facts[0] && /габарит|площад/i.test(p.facts[0].label))
    ? p.facts[0].value.toLowerCase().replace(/\s*м$/, '').replace(/×/g, 'x')
    : null;
  const kw = [
    `${p.title.toLowerCase()} проект`,
    `проект ${plural[p.type] || low}`,
    `готовый проект ${plural[p.type] || low}`,
    `${plural[p.type] || low} под ключ`,
    `купить проект ${gen[p.type] || low}`,
    `${low} с документацией`,
    `рабочий проект ${gen[p.type] || low}`,
    p.shortTitle.toLowerCase(),
    `${p.shortTitle.toLowerCase()} чертежи`,
    `заказать ${acc[p.type] || low} под ключ`,
  ];
  p.tags.forEach(t => {
    const tl = t.toLowerCase();
    if (tl !== low) kw.push(`${low} ${tl}`);
  });
  if (dims) kw.push(`проект ${plural[p.type] || low} ${dims}`);
  const keywords = [...new Set(kw)].slice(0, 20).join(', ');

  const seoHead = `
  <link rel="canonical" href="${canonical}">
  <meta name="description" content="${esc(desc)}">
  <meta name="keywords" content="${esc(keywords)}">
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "LocalBusiness",
    "@id": "${BASE}/#org",
    "name": "Династия Дерева",
    "description": "Строительство домов, бань, беседок, мангальных зон, навесов и гаражей под ключ в Москве и Московской области.",
    "url": "${BASE}/",
    "telephone": "+7 (901) 530-58-32",
    "email": "Dinastiadereva@gmail.com",
    "priceRange": "₽₽₽",
    "areaServed": "Москва и Московская область"
  }
  </script>
  <meta property="og:title" content="${esc(p.title)} — проект с документацией">
  <meta property="og:description" content="${esc(desc)}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="${canonical}">
  <meta property="og:image" content="${BASE}/${p.cover}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="${esc(p.title)} — проект с документацией">
  <meta name="twitter:description" content="${esc(desc)}">
  <meta name="twitter:image" content="${BASE}/${p.cover}">
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": ${p.price ? '"Product"' : '"CreativeWork"'},
    "name": ${JSON.stringify(p.title)},
    "description": ${JSON.stringify(p.description)},
    "image": "${BASE}/${p.cover}",
    "category": ${JSON.stringify(p.type)},${p.price ? `
    "offers": {
      "@type": "Offer",
      "price": "${p.price.replace(/\D/g, '')}",
      "priceCurrency": "RUB",
      "availability": "https://schema.org/InStock",
      "url": "${canonical}"
    },` : ''}
    "brand": { "@type": "Organization", "name": "Династия Дерева" }
  }
  </script>
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": [
      { "@type": "ListItem", "position": 1, "name": "Главная", "item": "${BASE}/" },
      { "@type": "ListItem", "position": 2, "name": "Каталог проектов", "item": "${BASE}/projects" },
      { "@type": "ListItem", "position": 3, "name": ${JSON.stringify(p.shortTitle)} }
    ]
  }
  </script>`;

  let page = tpl;
  /* контент вместо шаблонного main + seo-голова */
  page = page.replace(/<main>[\s\S]*<\/main>/, main.trim());
  page = page.replace('<title>Каталог проектов — беседки, дома и бани | Династия Дерева</title>', `<title>${esc(p.shortTitle)} — чертежи и документация</title>`);
  /* шаблонные description, keywords, canonical и JSON-LD из projects.html не нужны — у проекта свои */
  page = page.replace(/<meta name="description" content="[^"]*">(\r?\n)?/, '');
  page = page.replace(/<meta name="keywords" content="[^"]*">(\r?\n)?/, '');
  page = page.replace(/<link rel="canonical" href="[^"]*">(\r?\n)?/, '');
  page = page.replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>\n?/g, '');
  page = page.replace(/<!-- (FAQPage|LocalBusiness) \(автогенерация\) -->\n?/g, '');
  /* OG и Twitter из каталога описывают /projects — у страницы проекта свои (seoHead) */
  page = page.replace(/<meta (?:property="og:[^"]*"|name="twitter:[^"]*") content="[^"]*">(\r?\n)?/g, '');
  page = page.replace('</head>', seoHead + '\n</head>');
  /* статику рендерит сборка — клиентские рендереры не нужны
     (регулярка терпит версию кэша вида ?v=N) */
  page = page.replace(/<script src="assets\/js\/projects-data\.js(\?v=\d+)?"><\/script>\s*/, '');
  page = page.replace(/<script src="assets\/js\/projects-data-2\.js(\?v=\d+)?"><\/script>\s*/, '');
  page = page.replace(/<script src="assets\/js\/projects\.js(\?v=\d+)?"><\/script>\s*/, '');
  /* страница лежит в /projects/ — пути делаем корневыми */
  page = page.replace(/href="assets\//g, 'href="/assets/');
  page = page.replace(/src="assets\//g, 'src="/assets/');
  page = page.replace(/href="index\.html/g, 'href="/index.html');
  page = page.replace(/href="projects\.html/g, 'href="/projects.html');
  /* …и переводим в красивые относительные (../, без .html): работают и
     в подпапке хостинга (GitHub Pages / Netlify), и в корне домена */
  page = page.replace(/(href)="\/index\.html(#[^"]*)?"/g, '$1="../$2"');
  page = page.replace(/(href)="\/projects\.html"/g, '$1="../projects"');
  page = page.replace(/(href|src)="\//g, '$1="../');
  /* в srcset адресов несколько — префикс ../ нужен каждому */
  page = page.replace(/srcset="([^"]*)"/g, (m, list) => 'srcset="' + list.split(', ').map((u) => u.replace(/^\//, '../')).join(', ') + '"');

  if (writeIfChanged(path.join(ROOT, 'projects', `${p.id}.html`), page)) {
    changed++;
    console.log('• projects/' + p.id + '.html');
  }
  urls.push(canonical);
}

/* ---------- статические страницы (технологии и пр.) ---------- */
const STATIC_PAGES = ['keramoblok.html', 'gazoblok.html', 'brus.html', 'kombinirovannye-doma.html', 'karkas.html', 'fundament-plita.html', 'fundament-lenta.html', 'fundament-svai.html', 'mangalnye-zony.html', 'besedki.html', 'blog/zimnee-stroitelstvo.html'];
for (const sp of STATIC_PAGES) {
  if (fs.existsSync(path.join(ROOT, sp))) urls.push(BASE + '/' + sp.replace(/\.html$/, ''));
}
if (fs.existsSync(path.join(ROOT, 'blog/index.html'))) urls.push(BASE + '/blog');

/* ---------- sitemap.xml ---------- */
const today = new Date().toISOString().slice(0, 10);
const sitemap = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>${BASE}</loc><lastmod>${today}</lastmod><priority>1.0</priority></url>
  <url><loc>${BASE}/projects</loc><lastmod>${today}</lastmod><priority>0.8</priority></url>
  <url><loc>${BASE}/privacy</loc><lastmod>${today}</lastmod><priority>0.3</priority></url>
  <url><loc>${BASE}/terms</loc><lastmod>${today}</lastmod><priority>0.3</priority></url>
  <url><loc>${BASE}/contacts</loc><lastmod>${today}</lastmod><priority>0.4</priority></url>
  <url><loc>${BASE}/about</loc><lastmod>${today}</lastmod><priority>0.6</priority></url>
  <url><loc>${BASE}/bani</loc><lastmod>${today}</lastmod><priority>0.8</priority></url>
  <url><loc>${BASE}/doma</loc><lastmod>${today}</lastmod><priority>0.8</priority></url>
  <url><loc>${BASE}/fundamenty</loc><lastmod>${today}</lastmod><priority>0.8</priority></url>
${urls.slice(2).map((u) => `  <url><loc>${u}</loc><lastmod>${today}</lastmod><priority>0.9</priority></url>`).join('\n')}
</urlset>
`;
if (writeIfChanged(path.join(ROOT, 'sitemap.xml'), sitemap)) {
  changed++;
  console.log('• sitemap.xml (' + urls.length + ' URL)');
}

/* ---------- robots.txt ---------- */
/* ИИ-краулеры явно разрешены: контент сайта может использоваться
   для ответов ИИ-поиска (Нейро, AI Overviews, ChatGPT, Perplexity) */
const robots = `User-agent: *
Disallow: /server/

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-Web
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

Sitemap: ${BASE}/sitemap.xml
`;
if (writeIfChanged(path.join(ROOT, 'robots.txt'), robots)) {
  changed++;
  console.log('• robots.txt');
}
console.log('Готово. База: ' + BASE + '. Обновлено файлов: ' + changed + '.');
