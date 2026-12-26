# -*- coding: utf-8 -*-
"""
Парсер позиций сайта в выдаче Google.

Механика та же, что у yandex_positions.py, но открывается настоящий
Google Chrome и учитываются особенности его выдачи:

  - ссылки результатов в Google прямые (не обёрнуты в счётчики),
    поэтому сайт ищем и по ссылке блока, и по видимой строке URL (cite);
  - органический результат = блок с внешней ссылкой и заголовком h3;
    реклама (#tads / #bottomads) и виджеты в нумерацию не попадают;
  - страницы выдачи: ссылка «Следующая», запасной вариант — параметр &start=;
  - заглушки: согласие с куками (consent.google.com — нажимаем «Принять все»)
    и «Обнаружен необычный трафик» (/sorry/) — останавливаемся, реши капчу
    в окне браузера и нажми Enter в консоли.

Запуск:
  python tools/serp-parser/google_positions.py                     # ввод запросов с клавиатуры
  python tools/serp-parser/google_positions.py --queries queries.txt
  python tools/serp-parser/google_positions.py --site https://derevo-777.ru --depth 50 --queries queries.txt

Совет: при первом запуске можно залогиниться в аккаунт Google в открывшемся
окне — профиль хранится в tools/serp-parser/profile-chrome и переиспользуется.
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
CDP_PORT = 9224
PROFILE_DIR = os.path.join(SCRIPT_DIR, 'profile-chrome')
RESULTS_DIR = os.path.join(SCRIPT_DIR, 'results')

CHROME_PATHS = [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    os.path.expandvars(r'%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe'),
]


def find_browser(override):
    if override:
        if os.path.exists(override):
            return override
        sys.exit('Указанный --browser-exe не существует: ' + override)
    for p in CHROME_PATHS:
        if os.path.exists(p):
            return p
    sys.exit('Google Chrome не найден в стандартных путях.\n'
             'Укажи путь вручную: --browser-exe "C:\\...\\chrome.exe"')


def wait_cdp(port, timeout=25):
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
    """Зависимость проверяем ДО запуска браузера: иначе без playwright окно Chrome
    откроется и останется висеть, а ошибка пролетит в закрывшейся консоли."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit('Модуль playwright не установлен для этого Python:\n  %s\n'
                 'Установи его в командной строке:\n  "%s" -m pip install playwright'
                 % (sys.executable, sys.executable))
    return sync_playwright


def launch_browser(exe):
    """Chrome с отдельным профилем и портом отладки (на основном профиле
    свежие версии Chrome запрещают удалённую отладку — поэтому свой каталог)."""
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
        sys.exit('Chrome не открыл порт отладки %d за 25 секунд.' % CDP_PORT)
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


class GoogleSerp:
    def __init__(self, pw):
        self.browser = pw.chromium.connect_over_cdp('http://127.0.0.1:%d' % CDP_PORT)
        ctx = self.browser.contexts[0]
        self.page = ctx.pages[0] if ctx.pages else ctx.new_page()

    # ---------- служебное ----------

    def handle_consent(self):
        """Страница согласия с куками: нажимаем «Принять все».
        Возвращает True, если согласие обработано (кликнули)."""
        if 'consent.google' not in self.page.url:
            return False
        try:
            for sel in ['button:has-text("Принять все")', 'button:has-text("Я согласен")',
                        'button:has-text("Accept all")', '#dialog button[aria-label]']:
                btn = self.page.locator(sel).first
                if btn.count():
                    btn.click(timeout=3000)
                    time.sleep(random.uniform(1.5, 2.5))
                    return True
        except Exception:
            pass
        return False

    def is_captcha(self):
        if '/sorry/' in self.page.url:
            return True
        txt = (self.page.inner_text('body') or '')[:3000]
        return 'необычный трафик' in txt or 'unusual traffic' in txt

    def wait_results(self, timeout=15):
        try:
            self.page.wait_for_selector('#search, #rso', timeout=timeout * 1000)
            return True
        except Exception:
            return False

    # ---------- поиск ----------

    def type_query(self, query):
        try:
            self.page.goto('https://www.google.com/', timeout=30000, wait_until='domcontentloaded')
        except Exception:
            pass
        time.sleep(random.uniform(0.8, 1.6))
        self.handle_consent()
        try:
            box = self.page.wait_for_selector('textarea[name="q"], input[name="q"]', timeout=12000)
            box.click()
            self.page.keyboard.press('Control+A')
            self.page.keyboard.press('Delete')
            time.sleep(random.uniform(0.2, 0.5))
            self.page.keyboard.type(query, delay=random.randint(40, 90))
            time.sleep(random.uniform(0.4, 0.9))
            self.page.keyboard.press('Enter')
        except Exception:
            # главную не удалось — ищем адресом напрямую
            from urllib.parse import quote
            try:
                self.page.goto('https://www.google.com/search?q=' + quote(query),
                               timeout=30000, wait_until='domcontentloaded')
            except Exception:
                pass
        self.wait_results()
        time.sleep(random.uniform(0.7, 1.4))

    # ---------- разбор выдачи ----------

    def collect_items(self):
        """Органические результаты страницы в порядке показа.

        В текущей разметке Google: заголовок результата — h3, адрес сайта
        показан в cite, а реальные ссылки обёрнуты в редиректы
        /goto?url=… (в атрибуте href они относительные). Поэтому блоки
        берём по заголовкам h3, адрес — из cite, сайт ищем и по cite,
        и по расшифрованному редиректу, и по тексту блока. Блоки-сателлиты
        (ссылки под первым результатом) не считаются отдельными позициями —
        они дедуплицируются по общему контейнеру."""
        return self.page.evaluate("""
            () => {
              const seen = new Set();
              const out = [];
              const h3s = [...document.querySelectorAll('#search h3, #rso h3, main h3')];
              const decodeGoto = (href) => {
                try {
                  const m = /[?&]url=([^&]+)/.exec(href || '');
                  if (!m) return href;
                  let b64 = decodeURIComponent(m[1]).replace(/-/g, '+').replace(/_/g, '/');
                  const bin = atob(b64);
                  const u = /https?:\\/\\/[^\\x00-\\x20"'<>]+/.exec(bin);
                  return u ? u[0] : href;
                } catch (e) { return href; }
              };
              for (const h of h3s) {
                let a = h.closest('a');
                if (!a && h.parentElement) a = h.parentElement.querySelector('a[href]');
                const wrap = h.closest('div.tF2Cxc, div.N54PNb, div.MjjYud, div.g, div[data-hveid]') || h.parentElement;
                if (seen.has(wrap)) continue;
                const citeEl = wrap.querySelector('cite');
                const citeText = citeEl ? (citeEl.innerText || '').trim() : '';
                // внутренние блоки Google («похожие запросы» и т.п.) не считаем:
                // либо cite вида google.com/…, либо единственная ссылка —
                // поисковая страница Google (редиректы /goto?url= не трогаем)
                let internal = !!(citeText && /(^|[\\s.])google\\.[a-z.]+/i.test(citeText));
                if (!internal && a) {
                  const dec = decodeGoto(a.href);
                  if (/^https?:\\/\\/([a-z0-9.-]+\\.)?google\\.[a-z.]+\\/search\\?/i.test(dec)) internal = true;
                }
                if (internal) { seen.add(wrap); continue; }
                seen.add(wrap);
                const ad = !!wrap.closest('#tads, #bottomads, #taw, [data-text-ad]') ||
                           /Реклама|Спонсор|Sponsored/.test((wrap.innerText || '').slice(0, 120));
                const links = a ? [a.href, decodeGoto(a.href)] : [];
                out.push({
                  ad,
                  urlText: citeText,
                  links,
                  text: (wrap.innerText || '').slice(0, 600)
                });
              }
              return out;
            }
        """)

    @staticmethod
    def match_item(it, rx):
        if rx.search(it['urlText'] or ''):
            return it['urlText']
        for href in it['links']:
            if rx.search(href):
                return href
        if rx.search(it['text']):
            return it['urlText'] or (it['links'][0] if it['links'] else '')
        return None

    def next_page(self):
        """Кликаем «Следующая»; если не нашли — параметр &start= (шаг 10)."""
        href = self.page.evaluate("""
            () => {
              const cand = document.querySelector('#pnnext')
                || document.querySelector('a[aria-label*="Следующая"]')
                || document.querySelector('a[aria-label*="Next page"]');
              return cand ? cand.href : null;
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
            start = int(qs.get('start', ['0'])[0]) + 10
            qs['start'] = [str(start)]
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

        scanned = 0
        page_no = 1
        while True:
            if self.is_captcha():
                if not on_captcha():
                    return None, None, None, 'капча'
                time.sleep(1)
                self.wait_results(timeout=20)
                continue

            items = self.collect_items()
            organic = [it for it in items if not it['ad']]
            if debug:
                print('     [debug] стр.%d: органических %d%s' %
                      (page_no, len(organic),
                       (', адреса: ' + ' ; '.join(
                           (it['urlText'] or it['links'][0])[:45] for it in organic[:4]))
                        if organic else ''))
            if page_no == 1 and not organic and not items:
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
    ap = argparse.ArgumentParser(description='Позиции сайта в выдаче Google')
    ap.add_argument('--site', default=DEFAULT_SITE, help='сайт (по умолчанию %s)' % DEFAULT_SITE)
    ap.add_argument('--queries', help='файл с запросами, по одному в строке')
    ap.add_argument('--depth', type=int, default=50, help='глубина позиций (по умолчанию 50)')
    ap.add_argument('--browser-exe', help='путь к Chrome chrome.exe')
    ap.add_argument('--keep-browser', action='store_true', help='не закрывать браузер после проверки')
    ap.add_argument('--captcha-wait', type=int, default=1,
                    help='1 — ждать решения капчи вручную, 0 — закончить при капче')
    ap.add_argument('--debug', action='store_true', help='показывать число распарсенных блоков')
    args = ap.parse_args()

    site_domain = parse_domain(args.site)
    rx = domain_re(site_domain)
    queries = read_queries(args.queries)
    if not queries:
        sys.exit('Запросы не заданы.')
    print('Сайт: %s | поисковик: Google | глубина: топ-%d | запросов: %d' %
          (site_domain, args.depth, len(queries)))

    sync_playwright = load_playwright()
    exe = find_browser(args.browser_exe)
    print('Открываю Google Chrome…')
    proc = launch_browser(exe)

    def on_captcha():
        if not args.captcha_wait:
            print('  !! капча, а ожидание отключено — завершаю этот запрос')
            return False
        print('  !! Google показал «необычный трафик». Реши капчу в окне браузера, затем нажми Enter здесь…')
        try:
            input()
            return True
        except EOFError:
            return False

    rows = []
    try:
        pw = sync_playwright().start()
        serp = GoogleSerp(pw)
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
                'Запрос': q, 'Поисковик': 'Google', 'Позиция': status,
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
    print('\n================= ИТОГИ (Google, топ-%d) =================' % args.depth)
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
    out = os.path.join(RESULTS_DIR, 'google_%s.csv' % datetime.date.today().isoformat())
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
