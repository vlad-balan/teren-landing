# -*- coding: utf-8 -*-
"""
Парсер позиций сайта в выдаче Яндекса.

Как работает:
  1. Запускает настоящий Яндекс-Браузер (видимое окно) с отдельным профилем
     и портом удалённой отладки, подключается к нему через Playwright (CDP).
  2. Для каждого запроса: открывает yandex.ru, печатает запрос в поисковую
     строку «по-человечески» (посимвольно), жмёт Enter.
  3. В выдаче ищет сайт по ссылкам и тексту результатов — аналог Ctrl+F,
     но с номером позиции: считает органические результаты по порядку.
  4. Не нашёл на странице — кликает «Далее», пока не найдёт или не уйдёт
     за глубину поиска (по умолчанию топ-50).
  5. При капче останавливается: реши её в окне браузера и нажми Enter в консоли.
  6. Результат печатает в таблицу и сохраняет в CSV (папка results/).

Запуск:
  python tools/serp-parser/yandex_positions.py                     # всё по умолчанию + ввод запросов с клавиатуры
  python tools/serp-parser/yandex_positions.py --queries queries.txt
  python tools/serp-parser/yandex_positions.py --site https://derevo-777.ru --depth 50 --queries queries.txt

Аргументы:
  --site      сайт (по умолчанию https://derevo-777.ru)
  --queries   файл с запросами (по одному в строке; без файла — ввод с клавиатуры)
  --depth     глубина проверки позиций (по умолчанию 50)
  --browser-exe  путь к browser.exe, если стандартный не нашёлся
  --keep-browser  не закрывать браузер после проверки
  --captcha-wait  0 — не ждать решения капчи (сразу закончить), по умолчанию ждёт Enter

Совет: при первом запуске залогинись в Яндексе в открывшемся окне (профиль
хранится в tools/serp-parser/profile-yandex и переиспользуется) — с куками
авторизованного пользователя капчи появляются намного реже.
"""
import argparse
import csv
import datetime
import os
import random
import re
import subprocess
import sys
import time
import urllib.request

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SITE = 'https://derevo-777.ru'
CDP_PORT = 9223
PROFILE_DIR = os.path.join(SCRIPT_DIR, 'profile-yandex')
RESULTS_DIR = os.path.join(SCRIPT_DIR, 'results')

YANDEX_BROWSER_PATHS = [
    os.path.expandvars(r'%LOCALAPPDATA%\Yandex\YandexBrowser\Application\browser.exe'),
    r'C:\Program Files (x86)\Yandex\YandexBrowser\Application\browser.exe',
    r'C:\Program Files\Yandex\YandexBrowser\Application\browser.exe',
]

# служебные страницы Яндекса, которые не являются выдачей


def find_browser(override):
    if override:
        if os.path.exists(override):
            return override
        sys.exit('Указанный --browser-exe не существует: ' + override)
    for p in YANDEX_BROWSER_PATHS:
        if os.path.exists(p):
            return p
    sys.exit('Яндекс-Браузер не найден в стандартных путях.\n'
             'Укажи путь вручную: --browser-exe "C:\\...\\browser.exe"')


def wait_cdp(port, timeout=25):
    """Ждём, пока браузер поднимет порт отладки."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json/version' % port, timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.4)
    return False


def load_playwright():
    """Зависимость проверяем ДО запуска браузера: иначе без playwright окно браузера
    откроется и останется висеть, а ошибка пролетит в закрывшейся консоли."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit('Модуль playwright не установлен для этого Python:\n  %s\n'
                 'Установи его в командной строке:\n  "%s" -m pip install playwright'
                 % (sys.executable, sys.executable))
    return sync_playwright


def launch_browser(exe):
    """Открываем Яндекс-Браузер с отдельным профилем и портом отладки.
    Отдельный профиль: не трогаем твой основной, куки для входа в Яндекс
    сохраняются и переиспользуются между запусками."""
    os.makedirs(PROFILE_DIR, exist_ok=True)
    cmd = [
        exe,
        '--remote-debugging-port=%d' % CDP_PORT,
        '--user-data-dir=%s' % PROFILE_DIR,
        '--no-first-run',
        '--no-default-browser-check',
        '--restore-last-session=false',
        'about:blank',
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not wait_cdp(CDP_PORT):
        proc.terminate()
        sys.exit('Браузер не открыл порт отладки %d за 25 секунд.' % CDP_PORT)
    return proc


def kill_browser(proc):
    if proc and proc.poll() is None:
        subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'],
                       capture_output=True)


def parse_domain(site):
    site = site.strip()
    site = re.sub(r'^https?://', '', site, flags=re.I)
    site = re.sub(r'^www\.', '', site, flags=re.I)
    return site.rstrip('/').lower()


def domain_re(domain):
    """Граница слова слева, чтобы «derevo-777.ru.evil.com» не считался совпадением."""
    esc = re.escape(domain)
    return re.compile(r'(?<![\w.\-])' + esc, re.I)


def read_queries(path):
    if path:
        if not os.path.exists(path):
            sys.exit('Файл с запросами не найден: ' + path)
        lines = [l.strip() for l in open(path, encoding='utf-8')]
        return [l for l in lines if l and not l.startswith('#')]
    print('Вводи ключевые запросы, по одному в строке. Пустая строка — закончить.')
    queries = []
    while True:
        try:
            line = input('> ').strip()
        except EOFError:
            break
        if not line:
            break
        queries.append(line)
    return queries


class YandexSerp:
    def __init__(self, pw):
        self.browser = pw.chromium.connect_over_cdp('http://127.0.0.1:%d' % CDP_PORT)
        ctx = self.browser.contexts[0]
        self.page = ctx.pages[0] if ctx.pages else ctx.new_page()

    # ---------- служебное ----------

    def is_captcha(self):
        url = self.page.url
        if 'showcaptcha' in url or 'captcha' in url:
            return True
        txt = (self.page.inner_text('body') or '')[:3000]
        return 'Подтвердите, что запрос отправлен' in txt or 'не робот' in txt

    def wait_results(self, timeout=15):
        try:
            self.page.wait_for_selector('li.serp-item', timeout=timeout * 1000)
            return True
        except Exception:
            return False

    # ---------- поиск ----------

    def type_query(self, query):
        """Заходим на yandex.ru и печатаем запрос в строку поиска.
        Навигация ждёт только domcontentloaded: на свежем профиле событие
        load у Яндекса может не наступать минуту из-за фоновой нагрузки."""
        try:
            self.page.goto('https://yandex.ru/', timeout=30000, wait_until='domcontentloaded')
        except Exception:
            pass  # страница могла opened медленно — всё равно попробуем найти строку
        time.sleep(random.uniform(0.8, 1.6))
        try:
            box = self.page.wait_for_selector('input[name="text"]', timeout=12000)
            box.click()
            self.page.keyboard.press('Control+A')
            self.page.keyboard.press('Delete')
            time.sleep(random.uniform(0.2, 0.5))
            self.page.keyboard.type(query, delay=random.randint(40, 90))
            time.sleep(random.uniform(0.4, 0.9))
            self.page.keyboard.press('Enter')
        except Exception:
            # главную не удалось (нестандартная заставка) — идём адресом напрямую
            from urllib.parse import quote
            try:
                self.page.goto('https://yandex.ru/search/?text=' + quote(query),
                               timeout=30000, wait_until='domcontentloaded')
            except Exception:
                pass
        self.wait_results()
        time.sleep(random.uniform(0.7, 1.4))

    # ---------- разбор выдачи ----------

    def collect_items(self):
        """Список органических результатов страницы в порядке показа.
        Ссылки у Яндекса обёрнуты в счётчики yabs.yandex.ru/count/...,
        поэтому адрес сайта берём из видимой строки URL (cite) под заголовком."""
        return self.page.evaluate("""
            () => {
              const nodes = [...document.querySelectorAll('li.serp-item')];
              return nodes.map(el => {
                const ad = !!el.querySelector(
                  '[class*="Advert"], [aria-label="Реклама"], .serp-item_advert');
                let urlText = '';
                for (const c of el.querySelectorAll(
                    'cite, .organic__url-text, .organic__green-url, .organic__path, .Path-Text, .Path-Url, .Organic-Path')) {
                  const t = (c.innerText || '').trim();
                  if (t && !urlText) urlText = t;
                }
                const links = [...el.querySelectorAll('a[href]')].map(a => a.href);
                const text = (el.innerText || '').slice(0, 600);
                return { ad, urlText, links, text };
              });
            }
        """)

    @staticmethod
    def is_yandex_link(href):
        host = re.sub(r'^https?://', '', href or '', flags=re.I).split('/')[0].lower()
        return any(h in host for h in ('yandex.', 'ya.ru', 'dzen.ru', 'yabs.'))

    @classmethod
    def is_organic(cls, it):
        """Рекламу и колдунщики Яндекса (карты, виджеты — без строки URL
        и только с ссылками на яндекс-домены) в нумерацию позиций не берём."""
        if it['ad']:
            return False
        if it['urlText']:
            return True
        return any(not cls.is_yandex_link(l) for l in it['links'])

    @staticmethod
    def match_item(it, rx):
        if rx.search(it['urlText'] or ''):
            return it['urlText']
        for href in it['links']:
            if rx.search(href):
                return href
        if rx.search(it['text']):
            # сайт упомянут в тексте блока (колдунщик), ссылка не вытащена
            return it['urlText'] or (it['links'][0] if it['links'] else '')
        return None

    def next_page(self):
        """Кликаем «Далее» в пагинации; если кнопки нет — адресом с параметром p."""
        href = self.page.evaluate("""
            () => {
              const scopes = [document.querySelector('.pager'), document.body];
              for (const scope of scopes) {
                if (!scope) continue;
                for (const a of scope.querySelectorAll('a[href]')) {
                  const label = (a.getAttribute('aria-label') || '').trim();
                  const text = (a.innerText || '').trim().toLowerCase();
                  if (label === 'Далее' || text === 'далее') return a.href;
                }
                if (scope === document.querySelector('.pager')) continue;
                break;
              }
              return null;
            }
        """)
        if href:
            try:
                self.page.goto(href, timeout=30000, wait_until='domcontentloaded')
            except Exception:
                pass
        else:
            from urllib.parse import urlsplit, parse_qs, urlencode
            parts = urlsplit(self.page.url)
            qs = parse_qs(parts.query)
            p = int(qs.get('p', ['0'])[0]) + 1
            qs['p'] = [str(p)]
            new = parts._replace(query=urlencode(qs, doseq=True)).geturl()
            try:
                self.page.goto(new, timeout=30000, wait_until='domcontentloaded')
            except Exception:
                pass
        time.sleep(random.uniform(0.6, 1.2))
        return self.wait_results(timeout=12)

    # ---------- основной цикл одного запроса ----------

    def find_position(self, query, rx, depth, on_captcha, debug=False):
        self.type_query(query)
        retried = False

        scanned = 0     # сколько органических позиций уже просмотрено
        page_no = 1
        while True:
            if self.is_captcha():
                if not on_captcha():
                    return None, None, None, 'капча'
                time.sleep(1)
                self.wait_results(timeout=20)
                continue

            items = self.collect_items()
            organic = [it for it in items if self.is_organic(it)]
            if debug:
                print('     [debug] стр.%d: блоков %d, органических %d%s' %
                      (page_no, len(items), len(organic),
                       (', адреса: ' + ' ; '.join(
                           (it['urlText'] or '?')[:45] for it in organic[:4]))
                        if organic else ''))
            if page_no == 1 and not organic and not items:
                # в свежем профиле первый заход может попасть на заглушку
                # (куки-согласие, регион) — пробуем поиск ещё раз
                snippet = re.sub(r'\s+', ' ', (self.page.inner_text('body') or ''))[:220]
                if not retried:
                    retried = True
                    if debug:
                        print('     [debug] выдача не распознана (%s), повторяю поиск | %s' %
                              (self.page.url, snippet))
                    self.type_query(query)
                    continue
                if debug:
                    print('     [debug] страница не распознана: %s | текст: %s' % (self.page.url, snippet))
                return None, None, None, 'нет органической выдачи'

            for it in organic:
                scanned += 1
                if scanned > depth:
                    return None, None, None, 'не найден в топ-%d' % depth
                href = self.match_item(it, rx)
                if href:
                    return scanned, page_no, href, ''

            if scanned >= depth:
                return None, None, None, 'не найден в топ-%d' % depth

            if not self.next_page():
                return None, None, None, 'не найден (выдача закончилась на стр. %d)' % page_no
            page_no += 1
            time.sleep(random.uniform(1.5, 2.8))


def main():
    ap = argparse.ArgumentParser(description='Позиции сайта в выдаче Яндекса')
    ap.add_argument('--site', default=DEFAULT_SITE, help='сайт (по умолчанию %s)' % DEFAULT_SITE)
    ap.add_argument('--queries', help='файл с запросами, по одному в строке')
    ap.add_argument('--depth', type=int, default=50, help='глубина позиций (по умолчанию 50)')
    ap.add_argument('--browser-exe', help='путь к Яндекс-Браузеру browser.exe')
    ap.add_argument('--keep-browser', action='store_true', help='не закрывать браузер в конце')
    ap.add_argument('--captcha-wait', type=int, default=1,
                    help='1 — ждать решения капчи вручную, 0 — закончить при капче')
    ap.add_argument('--debug', action='store_true', help='показывать число распарсенных блоков')
    args = ap.parse_args()

    site_domain = parse_domain(args.site)
    rx = domain_re(site_domain)
    queries = read_queries(args.queries)
    if not queries:
        sys.exit('Запросы не заданы.')
    print('Сайт: %s | поисковик: Яндекс | глубина: топ-%d | запросов: %d' %
          (site_domain, args.depth, len(queries)))

    sync_playwright = load_playwright()
    exe = find_browser(args.browser_exe)
    print('Открываю Яндекс-Браузер…')
    proc = launch_browser(exe)

    def on_captcha():
        if not args.captcha_wait:
            print('  !! капча, а ожидание отключено — завершаю этот запрос')
            return False
        print('  !! Яндекс показал капчу. Реши её в окне браузера, затем нажми Enter здесь…')
        try:
            input()
            return True
        except EOFError:
            return False

    rows = []
    try:
        pw = sync_playwright().start()
        serp = YandexSerp(pw)
        for i, q in enumerate(queries, 1):
            pos, page_no, href, note = serp.find_position(q, rx, args.depth, on_captcha, debug=args.debug)
            if pos:
                msg = 'страница %d, позиция %d → %s' % (page_no, pos, href[:70])
                status = str(pos)
            else:
                msg = note or 'не найден'
                status = ''
            print('[%d/%d] %s — %s' % (i, len(queries), q, msg))
            rows.append({
                'Запрос': q, 'Поисковик': 'Яндекс', 'Позиция': status,
                'Страница': str(page_no) if pos else '', 'URL': (href or '')[:200],
                'Дата': datetime.date.today().isoformat(),
            })
            if i < len(queries):
                pause = random.uniform(4, 9)
                print('     пауза %.0f сек…' % pause)
                time.sleep(pause)
    finally:
        try:
            pw.stop()
        except Exception:
            pass
        if not args.keep_browser:
            kill_browser(proc)

    # ---------- итоги ----------
    print('\n================= ИТОГИ (Яндекс, топ-%d) =================' % args.depth)
    width = max(len(r['Запрос']) for r in rows)
    for r in rows:
        pos = r['Позиция'] or '—'
        print('  %s | %5s | %s' % (r['Запрос'].ljust(width), pos, r['URL'][:60]))
    found = [int(r['Позиция']) for r in rows if r['Позиция']]
    if found:
        print('Найдено: %d из %d | средняя позиция: %.1f' %
              (len(found), len(rows), sum(found) / len(found)))
    else:
        print('Найдено: 0 из %d' % len(rows))

    os.makedirs(RESULTS_DIR, exist_ok=True)
    out = os.path.join(RESULTS_DIR, 'yandex_%s.csv' % datetime.date.today().isoformat())
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['Запрос', 'Поисковик', 'Позиция', 'Страница', 'URL', 'Дата'],
                           delimiter=';')
        w.writeheader()
        w.writerows(rows)
    print('Сохранено: %s' % out)


def run():
    """Запуск с паузой перед выходом: при двойном клике по файлу окно консоли
    закрывается вместе с программой — итоги или текст ошибки не успеть прочитать."""
    try:
        main()
        code = 0
    except SystemExit as e:
        code = e.code
        if isinstance(code, str):
            print(code, file=sys.stderr)
            code = 1
        elif code is None:
            code = 0
    except Exception:
        import traceback
        traceback.print_exc()
        code = 1
    if sys.stdin.isatty():
        try:
            input('\nНажми Enter, чтобы закрыть окно…')
        except EOFError:
            pass
    sys.exit(code)


if __name__ == '__main__':
    run()
