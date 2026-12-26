/**
 * Блоки перелинковки на страницах технологий и фундаментов.
 * Вставляет перед </main> секцию карточек релевантных проектов
 * (+ перекрёстные ссылки для страниц фундаментов).
 * Запуск: node tools/gen-tech-links.mjs  (идемпотентно)
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { writeIfChanged } from './_write.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
globalThis.window = globalThis;
await import(pathToFileURL(path.join(ROOT, 'assets/js/projects-data.js')).href);
await import(pathToFileURL(path.join(ROOT, 'assets/js/projects-data-2.js')).href);
const DATA = globalThis.TEREM_PROJECTS;
const byId = Object.fromEntries(DATA.map(p => [p.id, p]));

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/* Карточки каталога: ширина обложки по CSS-сетке (3/2/1 колонки) и уменьшенные копии
   cover-480.webp / cover-800.webp из tools/gen-cover-variants.py. Исходный cover.webp
   перечисляется тоже: браузер не подставит src сам, и самые плотные экраны остались бы
   на копии 800 px. */
const CARD_SIZES = '(max-width: 640px) calc(100vw - 32px), (max-width: 980px) calc((100vw - 70px) / 2), (max-width: 1220px) calc((100vw - 92px) / 3), 376px';
const webpWidth = (file) => webpSize(file).w;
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
const imgDims = (file) => { const s = webpSize(file); return ` width="${s.w}" height="${s.h}"`; };
const cardSrcset = (cover) => {
  const base = cover.replace(/\.webp$/, '');
  return `${base}-480.webp 480w, ${base}-800.webp 800w, ${cover} ${webpWidth(cover)}w`;
};

function card(p) {
  const area = (p.facts || []).find(f => /площад/i.test(f.label));
  const price = p.price
    ? `<p class="proj-card__price">${p.priceLabel || 'Строительство под ключ'}<b>${esc(p.price)}</b></p>`
    : '';
  return `<article class="proj-card reveal">
        <a class="proj-card__media proj-card__media--img" href="projects/${p.id}">
          <img src="${p.cover}" srcset="${cardSrcset(p.cover)}" sizes="${CARD_SIZES}"${imgDims(p.cover)} alt="${esc(p.shortTitle)}" loading="lazy">
        </a>
        <div class="proj-card__body">
          <div class="proj-card__tags">${(p.tags || []).slice(0, 2).map(t => `<span>${esc(t)}</span>`).join('')}</div>
          <h3>${esc(p.shortTitle)}</h3>
          <ul class="proj-card__specs">
            ${area ? `<li>${esc(area.value)} застройки</li>` : ''}
            <li>Полная рабочая документация</li>
          </ul>
          <div class="proj-card__foot">
            ${price}
            <a class="link-btn" href="projects/${p.id}">Смотреть проект <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>
          </div>
        </div>
      </article>`;
}

/* сравнительная таблица над карточками (мангальные зоны): название, оснащение —
   теги без типа постройки, цена; строки по возрастанию цены */
function priceTable(items) {
  const rows = items.filter(p => p.price)
    .sort((a, b) => Number(a.price.replace(/\D/g, '')) - Number(b.price.replace(/\D/g, '')));
  if (!rows.length) return '';
  return `
    <div class="seo-table-wrap"><table class="seo-table">
      <thead>
        <tr><th>Мангальная зона</th><th>Оснащение</th><th>Цена под ключ</th><th></th></tr>
      </thead>
      <tbody>
${rows.map(p => `      <tr><td>${esc(p.shortTitle)}</td><td>${(p.tags || []).filter(t => t !== p.type).map(esc).join(', ')}</td><td><b>${esc(p.price)}</b></td><td><a href="/projects/${p.id}">смотреть</a></td></tr>`).join('\n')}
      </tbody>
    </table></div>
    <p style="font-size: 13.5px; color: var(--muted); margin-top: 10px;">Полный состав каждого комплекса — печь, дымоход, столешницы, электрика — смотрите на странице проекта.</p>`;
}

function projectsSection({ eyebrow, title, lead, ids, table }) {
  const items = ids.map(id => byId[id]).filter(Boolean);
  if (!items.length) return '';
  return `
<!-- ===================== ${eyebrow.toUpperCase()} (автогенерация) ===================== -->
<section class="section section--sand tech-projects">
  <div class="container">
    <header class="section__head">
      <p class="section__eyebrow">${eyebrow}</p>
      <h2 class="section__title">${title}</h2>
      ${lead ? `<p class="section__lead">${lead}</p>` : ''}
    </header>${table ? priceTable(items) : ''}
    <div class="projects__grid">
${items.map(card).join('\n')}
    </div>
  </div>
</section>
`;
}

const BARBEKU = DATA.filter(p => p.type === 'Барбекю комплекс').map(p => p.id);
const BANI = DATA.filter(p => p.type === 'Баня' && p.price).map(p => p.id)
  .concat(DATA.filter(p => p.type === 'Баня' && !p.price).map(p => p.id));

const PAGES = {
  'karkas.html': {
    eyebrow: 'Примеры проектов', title: 'Каркасные дома и бани — наши проекты',
    lead: 'Каждый проект построен по технологии, описанной выше: с рабочей документацией, узлами и сметой.',
    ids: ['banya-novoe-selco-2', 'yuzhnoe-sudakovo', 'vait-village', 'tarychevo'],
  },
  'brus.html': {
    eyebrow: 'Примеры проектов', title: 'Проекты из клееного бруса',
    lead: 'Бани из клееного бруса 200×200 — с полной рабочей документацией и строительством под ключ.',
    ids: ['duhanino', 'mozhaisk'],
  },
  'gazoblok.html': {
    eyebrow: 'Примеры проектов', title: 'Проекты из газоблока',
    lead: 'Дома и бани из газоблока Исткульт — проекты с документацией и ценой строительства под ключ.',
    ids: ['stupino', 'pribrejniy'],
  },
  'keramoblok.html': {
    eyebrow: 'Примеры проектов', title: 'Проект из керамоблока',
    lead: 'Дом «Терра» 13,8×9,8 — керамоблок, фальцевая кровля, тёплый контур за 12 780 000 ₽.',
    ids: ['dom-keramoblok'],
  },
  'bani.html': {
    eyebrow: 'Наши проекты', title: `Бани под ключ — ${BANI.length} проектов`,
    lead: 'Каждая баня построена по полному рабочему проекту: документация, смета и фиксированный срок в договоре.',
    ids: BANI,
  },
  'fundamenty.html': {
    eyebrow: 'Примеры проектов', title: 'Проекты на наших фундаментах',
    lead: 'Дома и бани каталога — с типом фундамента, выбранным по геологии участка, и ценой строительства под ключ.',
    ids: ['stupino', 'pribrejniy', 'dom-keramoblok', 'banya-7x7', 'tarychevo', 'vait-village'],
  },
  'mangalnye-zony.html': {
    eyebrow: 'Готовые проекты', title: 'Мангальные зоны и барбекю-комплексы: документация',
    lead: 'Девять реализованных комплексов — от угловой беседки до павильона летней кухни с панорамной топкой.',
    ids: BARBEKU,
    table: true,
  },
};

/* проекты по типу фундамента (для страниц фундаментов) */
const projectsWithFound = (re) => DATA.filter(p => {
  const f = (p.facts || []).find(x => /фундамент/i.test(x.label));
  return f && re.test(f.value);
}).map(p => p.id);

const FUND_PAGES = {
  'fundament-plita.html': {
    title: 'Проекты на монолитной плите',
    ids: projectsWithFound(/плит/i),
    cross: [['fundament-lenta', 'Ленточный фундамент'], ['fundament-svai', 'Свайный фундамент']],
  },
  'fundament-lenta.html': {
    title: 'Проекты на ленточном фундаменте',
    ids: projectsWithFound(/лент/i),
    cross: [['fundament-plita', 'Монолитная плита'], ['fundament-svai', 'Свайный фундамент']],
  },
  'fundament-svai.html': {
    title: 'Проекты на свайном фундаменте',
    ids: projectsWithFound(/свай|сваи/i),
    cross: [['fundament-plita', 'Монолитная плита'], ['fundament-lenta', 'Ленточный фундамент']],
  },
};

function insert(file, blockHtml) {
  const fp = path.join(ROOT, file);
  let html = fs.readFileSync(fp, 'utf8');
  /* идемпотентность: убираем прошлую автогенерацию (любой из блоков);
     \r? — файлы могут быть сохранены редактором с CRLF.
     Комментарий-маркер не обязателен: при пересборке страницы его могли
     удалить, блок опознаём и по классу секции — иначе вставится второй */
  html = html.replace(/\r?\n?(?:<!-- =+ [^\n\r]*(АВТОГЕНЕРАЦИЯ|автогенерация)[^\n\r]*=+ -->\r?\n?)?<section class="section(?: section--sand)? tech-projects">[\s\S]*?<\/section>\r?\n?/g, '');
  if (!blockHtml) { writeIfChanged(fp, html); return; }
  if (!html.includes('</main>')) { console.error('НЕТ </main>: ' + file); process.exitCode = 1; return; }
  html = html.replace('</main>', blockHtml + '\n</main>');
  if (writeIfChanged(fp, html)) console.log('• ' + file);
}

for (const [file, cfg] of Object.entries(PAGES)) {
  insert(file, projectsSection(cfg));
}

for (const [file, cfg] of Object.entries(FUND_PAGES)) {
  const cards = cfg.ids.length ? projectsSection({
    eyebrow: 'Примеры проектов', title: cfg.title,
    lead: 'Проекты из нашего каталога, где применён этот вид фундамента.',
    ids: cfg.ids,
  }) : '';
  const cross = `
<!-- ===================== ДРУГИЕ ВИДЫ ФУНДАМЕНТА И ХАБ (автогенерация) ===================== -->
<section class="section tech-projects">
  <div class="container">
    <h2 class="section__title" style="font-size: clamp(22px, 3vw, 30px);">Другие виды фундаментов и технологии строительства</h2>
    <p style="margin: 12px 0 18px; line-height: 1.9;">
      ${[[`/fundamenty`, `Все виды фундаментов: сравнение`]].concat(cfg.cross).map(([href, text]) => `<a class="pd-crosslinks-link" href="${href}" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">${text}</a>`).join('')}
      <a class="pd-crosslinks-link" href="karkas" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none; margin-right: 22px;">Каркасная технология</a>
      <a class="pd-crosslinks-link" href="projects" style="color: var(--pine, #2f5d50); font-weight: 600; border-bottom: 1px solid rgba(47,93,80,.35); text-decoration: none;">Все проекты</a>
    </p>
  </div>
</section>
`;
  insert(file, cards + cross);
}
console.log('Готово.');
