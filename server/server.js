/**
 * Бэкенд лендинга ««Династия Дерева»»:
 *  - раздаёт статику лендинга;
 *  - принимает заявки POST /api/leads и хранит их в SQLite;
 *  - заявки с одинаковым телефоном объединяются в один контакт
 *    (каждое обращение сохраняется в историю lead_messages);
 *  - админ-панель /admin (вход по паролю из config).
 *
 * Запуск:  npm start  (в папке server)
 */
import express from 'express';
import multer from 'multer';
import { DatabaseSync } from 'node:sqlite';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const PORT = process.env.PORT || 3000;

/* ---------- Конфиг (можно переопределить через переменные окружения) ---------- */
const ADMIN_PASSWORD = process.env.ADMIN_PASSWORD || 'admin123';
const DB_FILE = process.env.DB_FILE || path.join(__dirname, 'data', 'leads.db');

/* amoCRM (опционально): поддомен аккаунта и долгоживущий токен интеграции.
   Без пары значений в .env отправка в CRM отключена. */
const AMO_SUBDOMAIN = (process.env.AMO_SUBDOMAIN || '')
  .replace(/^https?:\/\//, '').replace(/\.amocrm\.ru.*$/, '').trim();
const AMO_TOKEN = (process.env.AMO_TOKEN || '').trim();

/* Статусы CRM: порядок массива = порядок колонок в админке.
   Добавить/переименовать/убрать статус — править только здесь. */
const STATUS_META = [
  { id: 'new', title: 'Новая' },
  { id: 'in_progress', title: 'В работе' },
  { id: 'lost', title: 'Отвалился' },
  { id: 'success', title: 'Успешно' },
];
const STATUSES = STATUS_META.map((s) => s.id);

/* ---------- База данных ---------- */
fs.mkdirSync(path.dirname(DB_FILE), { recursive: true });

const db = new DatabaseSync(DB_FILE);
db.exec(`
  CREATE TABLE IF NOT EXISTS leads (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    phone      TEXT    NOT NULL,          -- телефон в отображаемом виде
    phone_norm TEXT    NOT NULL UNIQUE,   -- только цифры, ключ объединения заявок
    name       TEXT,                      -- имя (обновляется на последнее непустое)
    status     TEXT    NOT NULL DEFAULT 'new',
    attention  INTEGER NOT NULL DEFAULT 0, -- 1 = новое обращение по старой заявке (⚠)
    created_at TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at TEXT                          -- дата последнего обращения
  );

  CREATE TABLE IF NOT EXISTS lead_messages (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id    INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    form       TEXT    NOT NULL,          -- hero | cta | quiz | modal ...
    subject    TEXT,                      -- тема заявки (с какой кнопки пришли)
    comment    TEXT,                      -- комментарий клиента
    quiz       TEXT,                      -- JSON с ответами квиза / строка ответов
    attachment TEXT,                      -- имя сохранённого файла на сервере
    attachment_name TEXT,                 -- исходное имя файла (для показа)
    meta       TEXT,                      -- JSON: ip, user-agent, referer
    created_at TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
  )
`);

/* Миграция: колонки вложений для существующей базы */
for (const col of ['attachment', 'attachment_name']) {
  const has = db.prepare(`PRAGMA table_info(lead_messages)`).all().some((c) => c.name === col);
  if (!has) db.exec(`ALTER TABLE lead_messages ADD COLUMN ${col} TEXT`);
}

/* Миграция: флаг внимания (⚠ новое обращение по существующей заявке) */
const hasAttention = db.prepare(`PRAGMA table_info(leads)`).all().some((c) => c.name === 'attention');
if (!hasAttention) db.exec(`ALTER TABLE leads ADD COLUMN attention INTEGER NOT NULL DEFAULT 0`);

/* Миграция статусов: старый 'done' теперь называется 'success' */
db.exec(`UPDATE leads SET status = 'success' WHERE status = 'done'`);

/* Миграция старой базы (до объединения заявок): перенос полей в историю */
const hasOldColumns = db
  .prepare(`PRAGMA table_info(leads)`)
  .all()
  .some((c) => c.name === 'form');

if (hasOldColumns) {
  try {
    db.exec(`ALTER TABLE leads ADD COLUMN phone_norm TEXT`);
  } catch { /* колонка уже есть */ }
  try {
    db.exec(`ALTER TABLE leads ADD COLUMN updated_at TEXT`);
  } catch { /* колонка уже есть */ }

  const oldRows = db
    .prepare(
      `SELECT id, phone, name, form, comment, subject, quiz, meta, created_at
       FROM leads WHERE phone_norm IS NULL`
    )
    .all();
  for (const r of oldRows) {
    const norm = normalizePhone(r.phone);
    if (!norm) { db.prepare('DELETE FROM leads WHERE id = ?').run(r.id); continue; }
    db.prepare(
      `UPDATE leads SET phone_norm = ?, updated_at = ? WHERE id = ?`
    ).run(norm, r.created_at, r.id);
    db.prepare(
      `INSERT INTO lead_messages (lead_id, form, subject, comment, quiz, meta, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?)`
    ).run(r.id, r.form || 'unknown', r.subject, r.comment, r.quiz, r.meta, r.created_at);
  }
}

/* Нормализация телефона: только цифры, 8 -> 7, без +7 -> добавляем 7 */
export function normalizePhone(input) {
  let d = String(input || '').replace(/\D/g, '');
  if (d.startsWith('8')) d = '7' + d.slice(1);
  if (d && !d.startsWith('7')) d = '7' + d;
  return d.length === 11 ? d : null;
}

/* ---------- amoCRM: заявки улетают в сделки ---------- */
async function amoApi(pathname, options = {}) {
  const res = await fetch(`https://${AMO_SUBDOMAIN}.amocrm.ru${pathname}`, {
    ...options,
    headers: {
      Authorization: `Bearer ${AMO_TOKEN}`,
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
  });
  const body = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) {
    const detail = body && body['validation-errors']
      ? JSON.stringify(body['validation-errors']).slice(0, 300)
      : JSON.stringify(body)?.slice(0, 200);
    throw new Error(`amo ${res.status} ${pathname}: ${detail}`);
  }
  return body;
}

/* Контакт линкуем по телефону (существующий) или создаём нового; сделка —
   через complex-запрос одним вызовом; детали заявки — примечанием к сделке */
async function pushAmoCRM(leadId, m) {
  if (!AMO_SUBDOMAIN || !AMO_TOKEN) return;
  try {
    const newContact = {
      name: m.name || 'Клиент с сайта',
      custom_fields_values: [{ field_code: 'PHONE', values: [{ value: m.phone }] }],
    };
    let contact = newContact;
    try {
      const found = await amoApi(`/api/v4/contacts?query=${encodeURIComponent(m.phone)}&limit=1`);
      if (Array.isArray(found) && found[0]) contact = { id: found[0].id };
    } catch { /* поиск не удался — создаём нового */ }

    const created = await amoApi('/api/v4/leads/complex', {
      method: 'POST',
      body: JSON.stringify([{
        name: `Заявка с сайта: ${m.subject || m.form}`,
        request_id: `site-${leadId}`,
        _embedded: { contacts: [contact] },
      }]),
    });
    const amoLeadId = Array.isArray(created) && created[0] ? created[0].id : null;

    if (amoLeadId) {
      const lines = [
        'Заявка с сайта derevo-777.ru',
        `Форма: ${m.form}${m.subject ? ` (${m.subject})` : ''}`,
        `Телефон: ${m.phone}`,
        m.name ? `Имя: ${m.name}` : null,
        m.comment ? `Комментарий: ${m.comment}` : null,
        m.quiz ? `Квиз: ${m.quiz}` : null,
        m.attachment ? `Вложение: ${m.attachment} (файл в нашей админке, заявка #${leadId})` : null,
        `Локальная заявка: /admin #${leadId}`,
      ].filter(Boolean);
      await amoApi(`/api/v4/leads/${amoLeadId}/notes`, {
        method: 'POST',
        body: JSON.stringify([{ note_type: 'common', text: lines.join('\n') }]),
      });
    }
    console.log(`[amo] сделка #${amoLeadId} создана по локальной заявке #${leadId}`);
  } catch (e) {
    console.error(`[amo] заявка #${leadId} не отправлена: ${e.message}`);
  }
}

/* ---------- Загрузка вложений (эскизы) ---------- */
const UPLOAD_DIR = process.env.UPLOAD_DIR || path.join(__dirname, 'data', 'uploads');
fs.mkdirSync(UPLOAD_DIR, { recursive: true });

/* Белый список расширений (мим-тип проверяем дополнительно) */
const FILE_EXT_WHITELIST = new Set(['.jpg', '.jpeg', '.png', '.webp', '.gif', '.pdf']);
const MIME_WHITELIST = new Set([
  'image/jpeg', 'image/jpg', 'image/png', 'image/webp', 'image/gif', 'application/pdf',
]);
const FILE_MAX_SIZE = 10 * 1024 * 1024; /* 10 МБ — общий лимит */
const IMG_MAX_SIZE = 5 * 1024 * 1024;  /* 5 МБ — отдельный лимит для фото */

const upload = multer({
  storage: multer.diskStorage({
    destination: (_req, _file, cb) => cb(null, UPLOAD_DIR),
    /* Случайное имя файла: исключает перезапись и path traversal через имя */
    filename: (_req, file, cb) => {
      const ext = path.extname(file.originalname).toLowerCase();
      cb(null, crypto.randomBytes(16).toString('hex') + (FILE_EXT_WHITELIST.has(ext) ? ext : ''));
    },
  }),
  limits: { fileSize: FILE_MAX_SIZE, files: 1 },
  fileFilter: (_req, file, cb) => {
    const ext = path.extname(file.originalname).toLowerCase();
    const extOk = FILE_EXT_WHITELIST.has(ext);
    const mimeOk = MIME_WHITELIST.has(file.mimetype);
    if (extOk && mimeOk) return cb(null, true);
    /* Подсовывать содержимое под чужим расширением не даём */
    cb(new multer.MulterError('LIMIT_UNEXPECTED_FILE'), false);
  },
});

/* ---------- Приложение ---------- */
const app = express();
app.use(express.json());

/* 301: дубли главной и повторные слэши (как в .htaccess на Beget) */
app.use((req, res, next) => {
  if (/^\/\?$/.test(req.url) || /^\/{2,}/.test(req.url)) {
    return res.redirect(301, '/');
  }
  if (/\/{2,}/.test(req.url)) {
    return res.redirect(301, req.url.replace(/\/{2,}/g, '/'));
  }
  /* /index, /index.html, /index/ — тот же контент, что у главной */
  if (/^\/index(\.html?)?\/?$/.test(req.path)) {
    return res.redirect(301, '/');
  }
  /* Слэш на конце -> без слэша: у страниц (contacts/ -> contacts) и у
     несуществующих адресов (conta/ -> conta). Реальные папки (assets/,
     images/) не трогаем — их отдаёт express.static */
  if (req.path.length > 1 && req.path.endsWith('/') && !path.extname(req.path)) {
    const stripped = req.path.replace(/\/+$/, '');
    let decoded = null;
    try { decoded = decodeURIComponent(stripped); } catch { /* кривой URL уйдёт в 404 как есть */ }
    if (decoded !== null) {
      const htmlPath = path.join(ROOT, decoded + '.html');
      const selfPath = path.join(ROOT, decoded);
      const pageExists = htmlPath.startsWith(ROOT) && fs.existsSync(htmlPath);
      const selfExists = selfPath.startsWith(ROOT) && fs.existsSync(selfPath);
      if (pageExists || !selfExists) return res.redirect(301, stripped);
    }
  }
  next();
});

/* Заголовки безопасности (как в .htaccess на Beget) */
const CSP = "default-src 'self'; script-src 'self' 'unsafe-inline' https://mc.yandex.ru https://yandex.ru https://yastatic.net https://www.googletagmanager.com; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob: https://mc.yandex.ru https://yastatic.net https://*.yandex.ru https://avatars.mds.yandex.net; font-src 'self' data:; connect-src 'self' https://mc.yandex.ru https://yandex.ru https://www.google-analytics.com https://*.google-analytics.com https://analytics.google.com; frame-src 'self' https://yandex.ru https://*.yandex.ru https://yastatic.net; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'; upgrade-insecure-requests";
app.use((_req, res, next) => {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('X-Frame-Options', 'SAMEORIGIN');
  res.setHeader('Referrer-Policy', 'strict-origin-when-cross-origin');
  res.setHeader('Content-Security-Policy', CSP);
  next();
});

/* Папка сервера (база, вложения, исходники) не должна быть доступна публично */
app.use('/server', (_req, res) => res.status(404).end());

/* Красивые адреса без .html: /projects, /projects/<id>, /brus и т.д. */
app.use((req, res, next) => {
  if (req.method !== 'GET' || req.path === '/' || path.extname(req.path)) return next();
  let decoded;
  try { decoded = decodeURIComponent(req.path); } catch { return next(); }
  const candidate = path.join(ROOT, decoded + '.html');
  if (candidate.startsWith(ROOT) && fs.existsSync(candidate)) return res.sendFile(candidate);
  next();
});

app.use(express.static(ROOT));

/* Простые сессии админки (в памяти — перезапуск сервера разлогинивает) */
const sessions = new Set();

function requireAdmin(req, res, next) {
  const token = req.headers['x-admin-token'] || req.query.token;
  if (token && sessions.has(token)) return next();
  res.status(401).json({ error: 'unauthorized' });
}

/* ---------- API: создание заявки (с объединением по телефону) ---------- */
app.post('/api/leads', (req, res) => {
  upload.single('file')(req, res, (err) => {
    if (err) {
      /* Ошибка multer: файл слишком большой или неразрешённый тип */
      if (err instanceof multer.MulterError) {
        return res.status(400).json({
          error: err.code === 'LIMIT_FILE_SIZE' ? 'file_too_large' : 'file_not_allowed',
        });
      }
      return res.status(400).json({ error: 'bad_request' });
    }

    /* Фото — не тяжелее 5 МБ (клиент их сжимает, это защита от обхода) */
    if (req.file) {
      const isImg = /^image\//.test(req.file.mimetype);
      if (isImg && req.file.size > IMG_MAX_SIZE) {
        fs.unlink(req.file.path, () => {});
        return res.status(400).json({ error: 'image_too_heavy' });
      }
    }

    const b = req.body || {};
    console.log(
      `[заявка] ${new Date().toLocaleTimeString('ru-RU')} форма=${b.form || '?'} ` +
      `тип=${req.headers['content-type'] || 'нет'} файл=${req.file ? req.file.originalname + ' (' + req.file.size + ' байт)' : 'нет'}`
    );
    const phone = String(b.phone || '').trim();
    const phoneNorm = normalizePhone(phone);
    if (!phoneNorm) {
      /* Некорректная заявка: приложенный файл не оставляем */
      if (req.file) fs.unlink(req.file.path, () => {});
      return res.status(400).json({ error: 'invalid_phone' });
    }

    const meta = JSON.stringify({
      ip: req.ip,
      ua: req.headers['user-agent'],
      referer: req.headers.referer,
    });

    /* Ищем существующий контакт по нормализованному номеру */
    let lead = db.prepare('SELECT * FROM leads WHERE phone_norm = ?').get(phoneNorm);

    let merged = true;
    if (!lead) {
      merged = false;
      const info = db
        .prepare('INSERT INTO leads (phone, phone_norm, name, updated_at) VALUES (?, ?, ?, datetime(\'now\', \'localtime\'))')
        .run(phone.slice(0, 30), phoneNorm, b.name ? String(b.name).slice(0, 200) : null);
      lead = { id: info.lastInsertRowid, name: b.name ? String(b.name).slice(0, 200) : null };
    } else {
      /* Контакт существует: обновляем имя (если пришло непустое и новое), дату
         и ставим флаг внимания — по этой заявке новое обращение (⚠) */
      const newName =
        b.name && String(b.name).trim() && String(b.name) !== lead.name
          ? String(b.name).slice(0, 200)
          : lead.name;
      db.prepare(
        `UPDATE leads SET name = ?, phone = ?, attention = 1, updated_at = datetime('now', 'localtime') WHERE id = ?`
      ).run(newName, phone.slice(0, 30), lead.id);
    }

    /* Каждое обращение — отдельная запись в истории */
    db.prepare(
      `INSERT INTO lead_messages (lead_id, form, subject, comment, quiz, attachment, attachment_name, meta)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)`
    ).run(
      lead.id,
      String(b.form || 'unknown').slice(0, 50),
      b.subject ? String(b.subject).slice(0, 300) : null,
      b.comment ? String(b.comment).slice(0, 2000) : null,
      b.quiz ? JSON.stringify(b.quiz) : (b.answers ? String(b.answers).slice(0, 2000) : null),
      req.file ? req.file.filename : null,
      req.file ? path.basename(req.file.originalname).slice(0, 200) : null,
      meta
    );

    /* amoCRM: создаём сделку и контакт; ответ формы не ждёт CRM */
    pushAmoCRM(lead.id, {
      phone,
      name: b.name ? String(b.name).slice(0, 200) : null,
      form: String(b.form || 'unknown').slice(0, 50),
      subject: b.subject ? String(b.subject).slice(0, 300) : null,
      comment: b.comment ? String(b.comment).slice(0, 2000) : null,
      quiz: b.quiz ? JSON.stringify(b.quiz).slice(0, 2000) : (b.answers ? String(b.answers).slice(0, 2000) : null),
      attachment: req.file ? path.basename(req.file.originalname).slice(0, 200) : null,
    });

    res.status(merged ? 200 : 201).json({ ok: true, merged });
  });
});

/* ---------- API: скачивание вложения (только админ) ---------- */
app.get('/api/files/:messageId', requireAdmin, (req, res) => {
  const msg = db
    .prepare('SELECT attachment, attachment_name FROM lead_messages WHERE id = ?')
    .get(req.params.messageId);
  if (!msg || !msg.attachment || !/^[a-f0-9]{32}(\.\w+)?$/.test(msg.attachment)) {
    return res.status(404).json({ error: 'not_found' });
  }
  const filePath = path.join(UPLOAD_DIR, msg.attachment);
  if (!filePath.startsWith(UPLOAD_DIR + path.sep)) return res.status(404).end();
  if (!fs.existsSync(filePath)) return res.status(404).json({ error: 'not_found' });
  /* asAttachment + явное имя файла — не отдаём как HTML, XSS через вложение исключён */
  res.download(filePath, msg.attachment_name || 'attachment');
});

/* ---------- API: список контактов со всеми обращениями (только для админа) ---------- */
app.get('/api/leads', requireAdmin, (req, res) => {
  const leads = db
    .prepare(
      `SELECT l.id, l.phone, l.name, l.status, l.attention, l.created_at, l.updated_at,
              COUNT(m.id) AS appeals
       FROM leads l LEFT JOIN lead_messages m ON m.lead_id = l.id
       GROUP BY l.id ORDER BY l.updated_at DESC, l.id DESC`
    )
    .all();

  const messages = db
    .prepare(
      `SELECT id, lead_id, form, subject, comment, quiz, attachment, attachment_name, meta, created_at
       FROM lead_messages ORDER BY id ASC`
    )
    .all();

  const parseJson = (s) => {
    if (!s) return null;
    try { return JSON.parse(s); } catch { return s; }
  };

  const byLead = new Map();
  for (const m of messages) {
    if (!byLead.has(m.lead_id)) byLead.set(m.lead_id, []);
    byLead.get(m.lead_id).push({ ...m, quiz: parseJson(m.quiz), meta: parseJson(m.meta) });
  }

  res.json(leads.map((l) => ({ ...l, messages: byLead.get(l.id) || [] })));
});

/* Сменить статус и/или сбросить флаг внимания */
app.patch('/api/leads/:id', requireAdmin, (req, res) => {
  const b = req.body || {};
  const sets = [];
  const vals = [];
  if (b.status !== undefined) {
    if (!STATUSES.includes(b.status)) return res.status(400).json({ error: 'bad_status' });
    sets.push('status = ?');
    vals.push(b.status);
  }
  if (b.attention !== undefined) {
    sets.push('attention = ?');
    vals.push(b.attention ? 1 : 0);
  }
  if (!sets.length) return res.status(400).json({ error: 'nothing_to_update' });
  vals.push(req.params.id);
  db.prepare(`UPDATE leads SET ${sets.join(', ')} WHERE id = ?`).run(...vals);
  res.json({ ok: true });
});

/* Список статусов CRM (для колонок админки) */
app.get('/api/statuses', requireAdmin, (req, res) => {
  res.json(STATUS_META);
});

/* Удалить контакт (вся история удалится по каскаду) */
app.delete('/api/leads/:id', requireAdmin, (req, res) => {
  db.prepare('DELETE FROM lead_messages WHERE lead_id = ?').run(req.params.id);
  db.prepare('DELETE FROM leads WHERE id = ?').run(req.params.id);
  res.json({ ok: true });
});

/* ---------- Вход в админку ---------- */
app.post('/api/admin/login', (req, res) => {
  if ((req.body?.password || '') !== ADMIN_PASSWORD) {
    return res.status(401).json({ error: 'wrong_password' });
  }
  const token = crypto.randomBytes(24).toString('hex');
  sessions.add(token);
  res.json({ token });
});

/* ---------- Админ-панель ---------- */
app.get('/admin', (req, res) => res.sendFile(path.join(__dirname, 'admin.html')));

/* ---------- Страница 404 ---------- */
app.use((_req, res) => {
  res.status(404).sendFile(path.join(ROOT, '404.html'));
});

app.listen(PORT, () => {
  console.log(`Сервер запущен: http://localhost:${PORT}`);
  console.log(`Админ-панель:   http://localhost:${PORT}/admin`);
});
