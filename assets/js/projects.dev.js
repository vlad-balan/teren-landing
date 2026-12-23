/* ============================================================
   Рендер каталога проектов (projects.html) и страницы проекта
   (project.html). Данные — в projects-data.js.
   ============================================================ */
(function () {
  'use strict';
  var DATA = window.TEREM_PROJECTS || [];

  function sheetUrl(p, n) {
    return encodeURI(p.pdfBase + p.pdfPattern.replace('{n}', n));
  }

  /* Карточки каталога показывают обложку шириной до ~380 CSS-пикселей, поэтому браузеру
     даются уменьшенные копии cover-480.webp / cover-800.webp (tools/gen-cover-variants.py).
     Ширину исходного cover.webp здесь узнать неоткуда, а без неё не перечислить его в srcset —
     когда карточке нужно больше 800 пикселей, отдаём исходный файл напрямую. */
  var CARD_SIZES = '(max-width: 640px) calc(100vw - 32px), (max-width: 980px) calc((100vw - 70px) / 2), (max-width: 1220px) calc((100vw - 92px) / 3), 376px';

  function cardSrcset(cover) {
    var base = cover.replace(/\.webp$/, '');
    return base + '-480.webp 480w, ' + base + '-800.webp 800w';
  }

  /* ширина карточки по той же сетке, что описана в CARD_SIZES */
  function cardWidth() {
    var vw = document.documentElement.clientWidth;
    if (vw <= 640) return vw - 32;
    if (vw <= 980) return (vw - 70) / 2;
    return (Math.min(vw, 1220) - 92) / 3;
  }

  /* ---------- Каталог: группы по типам (дома, бани, беседки, гаражи, навесы).
     Пустые категории не выводятся. ---------- */
  var catalogRoot = document.getElementById('projects-catalog');
  if (catalogRoot) {
    var order = ['Дом', 'Баня', 'Беседка', 'Гараж', 'Навес', 'Барбекю комплекс'];
    var labels = { 'Дом': 'Дома', 'Баня': 'Бани', 'Беседка': 'Беседки', 'Гараж': 'Гаражи', 'Навес': 'Навесы', 'Барбекю комплекс': 'Барбекю комплексы' };
    var groupIds = { 'Дом': 'cat-dom', 'Баня': 'cat-banya', 'Беседка': 'cat-besedka', 'Гараж': 'cat-garazh', 'Навес': 'cat-naves', 'Барбекю комплекс': 'cat-bbq' };
    /* типы, которых нет в списке, не теряем — выводим в конце как есть */
    DATA.forEach(function (p) {
      if (order.indexOf(p.type) < 0) order.push(p.type);
    });

    var fullCover = cardWidth() * (window.devicePixelRatio || 1) > 800;

    function card(p) {
      var tags = p.tags.map(function (t) { return '<span>' + t + '</span>'; }).join('');
      return (
        '<article class="proj-card reveal is-visible">' +
        '<a class="proj-card__media proj-card__media--img" href="projects/' + p.id + '">' +
        '<img src="' + p.cover + '"' + (fullCover ? '' : ' srcset="' + cardSrcset(p.cover) + '" sizes="' + CARD_SIZES + '"') + ' alt="' + p.shortTitle + '" loading="lazy"></a>' +
        '<div class="proj-card__body">' +
        '<div class="proj-card__tags">' + tags + '</div>' +
        '<h3>' + p.shortTitle + '</h3>' +
        '<ul class="proj-card__specs"><li>' + p.facts.slice(0, 3).map(function (f) { return f.value; }).join(' · ') + '</li></ul>' +
        '<div class="proj-card__foot">' +
        '<p class="proj-card__price">' + (p.price ? (p.priceLabel || 'Строительство под ключ') + '<b>' + p.price + '</b>' : 'Проект<b>доступен к заказу</b>') + '</p>' +
        '<a class="link-btn" href="projects/' + p.id + '">Смотреть проект <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>' +
        '</div></div></article>'
      );
    }

    catalogRoot.innerHTML = order.map(function (type) {
      var items = DATA.filter(function (p) { return p.type === type; });
      if (!items.length) return '';
      var label = labels[type] || type;
      return '<section class="cat-group"' + (groupIds[type] ? ' id="' + groupIds[type] + '"' : '') + '>' +
        '<h2 class="cat-group__title">' + label + '</h2>' +
        '<div class="projects__grid">' + items.map(card).join('') + '</div>' +
        '</section>';
    }).join('');

    /* Якорь категории (#cat-dom, #cat-bbq …): браузер прыгает к фрагменту до
       того, как каталог отрисован скриптом, — прокручиваем сами */
    if (location.hash) {
      var anchorTarget = document.getElementById(location.hash.slice(1));
      if (anchorTarget && anchorTarget.classList.contains('cat-group')) {
        setTimeout(function () { anchorTarget.scrollIntoView({ block: 'start', behavior: 'instant' }); }, 50);
      }
    }
  }

  /* ---------- Страница проекта ---------- */
  var root = document.getElementById('project-root');
  /* data-p-атрибуты есть только на рантаймовой project.html?id=…;
     на статических страницах /projects/<id>.html этого блока нет — выходим,
     чтобы не затирать свёрстанный сборкой контент */
  if (!root || !document.querySelector('[data-p="cover"]')) return;

  var id = new URLSearchParams(location.search).get('id');
  var p = DATA.find(function (x) { return x.id === id; }) || DATA[0];
  if (!p) { root.innerHTML = '<p>Проект не найден.</p>'; return; }

  document.title = p.title + ' — проект | Династия Дерева';
  var crumb = document.querySelector('[data-p="crumb"]');
  if (crumb) crumb.textContent = p.shortTitle;

  /* Герой проекта */
  root.querySelector('[data-p="cover"]').src = p.cover;
  root.querySelector('[data-p="cover"]').alt = p.title;
  root.querySelector('[data-p="title"]').textContent = p.title;
  root.querySelector('[data-p="tags"]').innerHTML = p.tags.map(function (t) { return '<span>' + t + '</span>'; }).join('');
  root.querySelector('[data-p="desc"]').textContent = p.description;
  root.querySelector('[data-p="facts"]').innerHTML = p.facts.map(function (f) {
    return '<div class="pd-fact"><span>' + f.label + '</span><b>' + f.value + '</b></div>';
  }).join('');
  root.querySelector('[data-p="features"]').innerHTML = p.features.map(function (f) {
    return '<li><svg class="icon" aria-hidden="true"><use href="#i-check"/></svg>' + f + '</li>';
  }).join('');

  /* Галерея: клик открывает соответствующий лист PDF */
  document.querySelector('[data-p="gallery"]').innerHTML = p.gallery.map(function (g) {
    return (
      '<a class="pgal__item" href="' + sheetUrl(p, g.sheet) + '" target="_blank" rel="noopener">' +
      '<img src="' + g.src + '" alt="' + g.caption + '" loading="lazy">' +
      '<span class="pgal__cap"><svg class="icon" aria-hidden="true"><use href="#i-doc"/></svg>' + g.caption + ' · лист ' + g.sheet + '</span></a>'
    );
  }).join('');

  /* Состав документации */
  document.querySelector('[data-p="docs"]').innerHTML = p.docs.map(function (g) {
    var items = g.sheets.map(function (s) {
      return '<li><a href="' + sheetUrl(p, s.n) + '" target="_blank" rel="noopener">' +
        '<b>Лист ' + s.n + '</b><span>' + s.t + '</span>' +
        '<svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a></li>';
    }).join('');
    return '<div class="pdocs__group"><h3>' + g.group + ' <i>' + g.sheets.length + '</i></h3><ul>' + items + '</ul></div>';
  }).join('');

  /* Полный PDF */
  var full = document.querySelector('[data-p="pdf-full"]');
  if (full) {
    full.href = encodeURI(p.pdfFull);
    full.querySelector('[data-p="pdf-size"]').textContent = p.pdfFullSize;
  }
})();
