/**
 * Запись без лишних изменений — общая для генераторов.
 *
 * Страницы после генерации правят и переформатируют, поэтому вывод генератора
 * может отличаться от файла в репозитории только отступами, пустыми строками
 * и переводами строк (CRLF/LF). Такая разница ничего не значит, и записывать
 * её не нужно — иначе каждый запуск конвейера помечает десятки файлов
 * и настоящие изменения за ними не видно.
 */
import fs from 'node:fs';

const sameText = (a, b) => a.replace(/\s+/g, ' ').trim() === b.replace(/\s+/g, ' ').trim();

/** Пишет файл, если содержимое действительно изменилось. true — файл записан. */
export function writeIfChanged(file, content) {
  if (fs.existsSync(file) && sameText(fs.readFileSync(file, 'utf8'), content)) return false;
  fs.writeFileSync(file, content, 'utf8');
  return true;
}
