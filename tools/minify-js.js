// -*- обработка -*-
// Минификация assets/js/*.js через terser: читаемые исходники сохраняются
// рядом как <имя>.dev.js, минифицированная версия пишется на место оригинала.
// Запуск из папки server: node ../tools/minify-js.js
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const JS_DIR = path.join(ROOT, 'assets', 'js');
const { minify } = require(path.join(ROOT, 'server', 'node_modules', 'terser'));

(async () => {
  const files = fs.readdirSync(JS_DIR).filter(f => f.endsWith('.js') && !f.endsWith('.dev.js'));
  let totalBefore = 0, totalAfter = 0, gzBefore = 0, gzAfter = 0;
  const zlib = require('zlib');

  for (const f of files) {
    const full = path.join(JS_DIR, f);
    const dev = full.replace('.js', '.dev.js');
    if (!fs.existsSync(dev)) fs.writeFileSync(dev, fs.readFileSync(full, 'utf8'));
    // источник правок — dev-файл
    const src = fs.readFileSync(fs.existsSync(dev) ? dev : full, 'utf8');

    const result = await minify(src, {
      compress: { passes: 2 },
      mangle: true,
      format: { comments: false },
    });
    if (result.error) throw new Error(f + ': ' + result.error);
    const out = result.code;
    fs.writeFileSync(full, out);

    const b = Buffer.from(src, 'utf8'), a = Buffer.from(out, 'utf8');
    const gb = zlib.gzipSync(b), ga = zlib.gzipSync(a);
    totalBefore += b.length; totalAfter += a.length;
    gzBefore += gb.length; gzAfter += ga.length;
    console.log(`${f}: ${b.length} → ${a.length} байт (−${100 - Math.round(a.length * 100 / b.length)}%), gzip ${gb.length} → ${ga.length}`);
  }
  console.log(`ИТОГО: ${totalBefore} → ${totalAfter} байт (−${100 - Math.round(totalAfter * 100 / totalBefore)}%)`);
  console.log(`ИТОГО gzip: ${gzBefore} → ${gzAfter} байт (−${100 - Math.round(gzAfter * 100 / gzBefore)}%)`);
})();
