// 產生 review/catalog.json：複習系統可複習的課程、小節與題目清單。
// 課程清單唯一來源是 index.html 的 posts 與 seriesMeta，各課程 HTML 的小節依 review/js/units.js 的規則篩選。
// 用法：node scripts/build-review-catalog.mjs [--check]
//   無參數：寫入 review/catalog.json；--check：不寫檔，目錄過期時回傳 1。

import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import vm from 'node:vm';
import { SKIPPED, isUnit, kindOf, splitEyebrow, unitId, unitTitle } from '../review/js/units.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const MAX_LISTED = 40;
const UNIT_ID_FORMAT = /^[a-z0-9_]+\/[A-Za-z0-9_.#-]+$/;

// ---------- index.html ----------

export function extractIndexData(html) {
  const text = html.replace(/^\uFEFF/, '');
  const start = text.indexOf('const COURSE_DATE');
  const end = text.indexOf('const postContainer');
  const meta = /const seriesMeta = \{[\s\S]*?\n\};/.exec(text);
  if (start < 0 || end < 0 || end <= start || !meta) {
    throw new Error(
      'index.html 找不到課程清單的錨點（const COURSE_DATE、const postContainer、const seriesMeta）。'
      + '請確認首頁 script 的結構沒有改變，或同步更新 scripts/build-review-catalog.mjs。'
    );
  }
  let posts;
  let seriesMeta;
  try {
    posts = vm.runInNewContext(`${text.slice(start, end)}\n;posts`, {}, { timeout: 2000 });
    seriesMeta = vm.runInNewContext(`${meta[0]}\n;seriesMeta`, {}, { timeout: 2000 });
  } catch (error) {
    throw new Error(`index.html 的課程清單無法執行：${error.message}`);
  }
  if (!Array.isArray(posts) || posts.length === 0) throw new Error('index.html 的 posts 是空的。');
  if (!seriesMeta || typeof seriesMeta !== 'object') throw new Error('index.html 的 seriesMeta 無法讀取。');
  return { posts, seriesMeta };
}

// ---------- HTML ----------

const NAMED_ENTITIES = {
  amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ',
  hellip: '…', mdash: '—', ndash: '–', middot: '·', times: '×', rarr: '→', larr: '←',
  lsquo: '‘', rsquo: '’', ldquo: '“', rdquo: '”', copy: '©', laquo: '«', raquo: '»'
};

export function decodeEntities(text) {
  return text.replace(/&(#x[0-9a-f]+|#\d+|[a-z][a-z0-9]*);/gi, (whole, body) => {
    if (body[0] === '#') {
      const code = body[1].toLowerCase() === 'x' ? parseInt(body.slice(2), 16) : parseInt(body.slice(1), 10);
      return Number.isFinite(code) && code <= 0x10ffff ? String.fromCodePoint(code) : whole;
    }
    return Object.hasOwn(NAMED_ENTITIES, body) ? NAMED_ENTITIES[body] : whole;
  });
}

export function plainText(html) {
  const stripped = html.replace(/<br\s*\/?>/gi, ' ').replace(/<[^>]*>/g, '');
  return decodeEntities(stripped).replace(/\s+/g, ' ').trim();
}

const VOID_TAGS = new Set([
  'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'
]);
// 結尾標籤可省略的元素不入堆疊，避免漏寫結尾標籤時誤判層級。
const OPTIONAL_CLOSE = new Set(['p', 'li', 'dt', 'dd', 'tr', 'td', 'th', 'option', 'thead', 'tbody', 'tfoot']);
const RAW_TEXT = new Set(['script', 'style', 'textarea']);

function parseAttributes(source) {
  const attributes = {};
  const pattern = /([^\s=/"'<>]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
  let match;
  while ((match = pattern.exec(source))) {
    attributes[match[1].toLowerCase()] = match[2] ?? match[3] ?? match[4] ?? '';
  }
  return attributes;
}

// 回傳 lesson-article 的直接子 <section>（id、class 與內部 HTML）。
export function extractSections(html) {
  const text = html.replace(/^\uFEFF/, '');
  const tagPattern = /<!--[\s\S]*?-->|<(\/?)([a-zA-Z][a-zA-Z0-9-]*)((?:"[^"]*"|'[^']*'|[^>"'])*)>/g;
  const stack = [];
  const sections = [];
  let articleDepth = -1;
  let open = null;
  let match;
  while ((match = tagPattern.exec(text))) {
    if (match[0].startsWith('<!--')) continue;
    const closing = match[1] === '/';
    const name = match[2].toLowerCase();
    const rest = match[3];
    if (closing) {
      const index = stack.map((item) => item.name).lastIndexOf(name);
      if (index < 0) continue;
      const [popped] = stack.splice(index);
      if (open && popped === open.node) {
        sections.push({ ...open.info, html: text.slice(open.innerStart, match.index) });
        open = null;
      }
      if (index <= articleDepth) articleDepth = -1;
      continue;
    }
    if (RAW_TEXT.has(name)) {
      const end = text.toLowerCase().indexOf(`</${name}`, tagPattern.lastIndex);
      tagPattern.lastIndex = end < 0 ? text.length : end;
      continue;
    }
    if (VOID_TAGS.has(name) || rest.trimEnd().endsWith('/') || OPTIONAL_CLOSE.has(name)) continue;
    const attributes = parseAttributes(rest);
    const node = { name };
    const classes = (attributes.class ?? '').split(/\s+/).filter(Boolean);
    const isDirectChild = articleDepth >= 0 && stack.length === articleDepth + 1;
    stack.push(node);
    if (name === 'article' && articleDepth < 0 && classes.includes('lesson-article')) {
      articleDepth = stack.length - 1;
    } else if (name === 'section' && isDirectChild && !open) {
      open = {
        node,
        innerStart: tagPattern.lastIndex,
        info: { id: attributes.id ?? '', classes }
      };
    }
  }
  return { hasArticle: sections.length > 0 || articleDepth >= 0 || /class="[^"]*\blesson-article\b/.test(text), sections };
}

function firstMatch(html, pattern) {
  const match = pattern.exec(html);
  return match ? plainText(match[1]) : '';
}

export function parseLessonHtml(html, lessonPath) {
  const { hasArticle, sections } = extractSections(html);
  const units = [];
  const skipped = [];
  for (const section of sections) {
    const eyebrow = firstMatch(section.html, /<span[^>]*class="[^"]*\bsection-eyebrow\b[^"]*"[^>]*>([\s\S]*?)<\/span>/i);
    const heading = firstMatch(section.html, /<h2\b[^>]*>([\s\S]*?)<\/h2>/i);
    if (!isUnit(lessonPath, section.id, section.classes)) {
      const id = unitId(lessonPath, section.id);
      if (id && SKIPPED.has(id)) skipped.push(id);
      continue;
    }
    const { label, tags } = splitEyebrow(eyebrow);
    units.push({
      id: unitId(lessonPath, section.id),
      anchor: section.id,
      title: unitTitle(heading, eyebrow),
      label,
      tags
    });
  }
  return { hasArticle, units, skipped };
}

// ---------- 目錄 ----------

export function seriesIdOf(short) {
  return short.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}

export function buildCatalog(root = ROOT) {
  const indexHtml = readFileSync(path.join(root, 'index.html'), 'utf8');
  const { posts, seriesMeta } = extractIndexData(indexHtml);
  const seriesList = [];
  const byCategory = new Map();
  const seen = new Map();
  const foundSkipped = new Set();
  const notices = [];

  for (const post of posts) {
    const category = post.category;
    const meta = seriesMeta[category];
    if (!meta) throw new Error(`seriesMeta 沒有「${category}」的設定（${post.href}）。`);
    const number = /第\s*(\d+)\s*\//.exec(post.series ?? '');
    if (!number) throw new Error(`無法從 series 欄位取得堂數編號：${post.href}（${post.series}）`);
    if (!post.href || !post.title) throw new Error(`posts 有項目缺少 href 或 title（${category}）。`);

    const file = path.join(root, ...post.href.split('/'));
    if (!existsSync(file)) throw new Error(`index.html 列出的課程檔案不存在：${post.href}`);
    const parsed = parseLessonHtml(readFileSync(file, 'utf8'), post.href);
    for (const id of parsed.skipped) foundSkipped.add(id);
    if (!parsed.hasArticle || parsed.units.length === 0) {
      notices.push(`略過沒有複習單位的課程：${post.href}`);
      continue;
    }

    let series = byCategory.get(category);
    if (!series) {
      const id = seriesIdOf(meta.short ?? category);
      if (!id) throw new Error(`無法由 seriesMeta 推得「${category}」的 series id。`);
      series = {
        id,
        category,
        name: meta.label ?? category,
        accent: meta.accent,
        kind: 'section',
        folders: [],
        questions: existsSync(path.join(root, 'review', 'questions', `${id}.json`)) ? `questions/${id}.json` : null,
        lessons: []
      };
      byCategory.set(category, series);
      seriesList.push(series);
    }
    const folder = post.href.split('/')[1];
    if (!series.folders.includes(folder)) series.folders.push(folder);

    const isProblem = parsed.units.every((unit) => kindOf(unit.id) === 'problem');
    if (isProblem) series.kind = 'problem';

    const units = parsed.units.map((unit) => {
      if (!UNIT_ID_FORMAT.test(unit.id) || unit.id.length > 160) {
        throw new Error(`單位 id 格式不符：${unit.id}（${post.href}）。請調整該小節的 id。`);
      }
      if (!unit.title) throw new Error(`單位標題是空的：${unit.id}（${post.href}）`);
      if (seen.has(unit.id)) throw new Error(`單位 id 重複：${unit.id}（${seen.get(unit.id)} 與 ${post.href}）`);
      seen.set(unit.id, post.href);
      const entry = { anchor: unit.anchor, title: unit.title, label: unit.label };
      if (isProblem) entry.tags = unit.tags;
      return entry;
    });

    series.lessons.push({ n: number[1].padStart(2, '0'), title: post.title, path: post.href, units });
  }

  for (const id of SKIPPED) {
    if (!foundSkipped.has(id)) notices.push(`SKIPPED 的項目在課程中找不到（可能已改名）：${id}`);
  }
  return { catalog: { series: seriesList }, notices };
}

// ---------- 輸出 ----------

const isInline = (value) => Array.isArray(value)
  ? value.every((item) => item === null || typeof item !== 'object')
  : value && typeof value === 'object' && 'anchor' in value;

function serialize(value, indent = '') {
  if (value === null || typeof value !== 'object') return JSON.stringify(value);
  if (isInline(value)) {
    if (Array.isArray(value)) return `[${value.map((item) => JSON.stringify(item)).join(', ')}]`;
    return `{ ${Object.entries(value).map(([key, item]) => `${JSON.stringify(key)}: ${JSON.stringify(item)}`).join(', ')} }`;
  }
  const inner = `${indent}  `;
  if (Array.isArray(value)) {
    if (value.length === 0) return '[]';
    return `[\n${value.map((item) => inner + serialize(item, inner)).join(',\n')}\n${indent}]`;
  }
  const entries = Object.entries(value);
  if (entries.length === 0) return '{}';
  return `{\n${entries.map(([key, item]) => `${inner}${JSON.stringify(key)}: ${serialize(item, inner)}`).join(',\n')}\n${indent}}`;
}

export function serializeCatalog(catalog) {
  return `${serialize(catalog)}\n`;
}

export function unitIdsOf(catalog) {
  const ids = [];
  for (const series of catalog.series ?? []) {
    for (const lesson of series.lessons) {
      for (const unit of lesson.units) ids.push(unitId(lesson.path, unit.anchor));
    }
  }
  return ids;
}

export function diffIds(previous, next) {
  const before = new Set(previous);
  const after = new Set(next);
  return {
    added: next.filter((id) => !before.has(id)),
    removed: previous.filter((id) => !after.has(id))
  };
}

function readExisting(file) {
  if (!existsSync(file)) return { text: null, catalog: null };
  // git 的 autocrlf 會在 Windows 把換行改成 CRLF，比對前先還原。
  const text = readFileSync(file, 'utf8').replace(/\r\n/g, '\n');
  try {
    return { text, catalog: JSON.parse(text) };
  } catch {
    return { text, catalog: null };
  }
}

export function main(argv = process.argv.slice(2), root = ROOT) {
  const check = argv.includes('--check');
  const target = path.join(root, 'review', 'catalog.json');
  let built;
  try {
    built = buildCatalog(root);
  } catch (error) {
    console.error(`錯誤：${error.message}`);
    return 2;
  }
  const { catalog, notices } = built;
  for (const notice of notices) console.log(`提示：${notice}`);

  const output = serializeCatalog(catalog);
  const existing = readExisting(target);
  const nextIds = unitIdsOf(catalog);
  const { added, removed } = diffIds(existing.catalog ? unitIdsOf(existing.catalog) : [], nextIds);
  const upToDate = existing.text === output;

  if (!existing.catalog) console.log('找不到可比較的既有目錄，視為首次產生。');
  else if (added.length) console.log(`新增 ${added.length} 個單位：\n  ${added.slice(0, MAX_LISTED).join('\n  ')}${added.length > MAX_LISTED ? `\n  …另有 ${added.length - MAX_LISTED} 個` : ''}`);
  if (removed.length) {
    console.log(`消失 ${removed.length} 個單位：\n  ${removed.join('\n  ')}`);
    console.log('警告：有單位從目錄消失，既有的複習紀錄會對不上原文。');
  }

  let total = 0;
  for (const series of catalog.series) {
    const count = series.lessons.reduce((sum, lesson) => sum + lesson.units.length, 0);
    total += count;
    console.log(`${series.id.padEnd(16)} ${String(series.lessons.length).padStart(3)} 堂  ${String(count).padStart(4)} 個單位`);
  }
  console.log(`總計 ${catalog.series.reduce((sum, series) => sum + series.lessons.length, 0)} 堂，${total} 個單位`);

  if (check) {
    if (upToDate) {
      console.log('review/catalog.json 已是最新。');
      return 0;
    }
    if (!added.length && !removed.length) console.log('單位 id 沒有變動，但標題、標籤或系列設定與目前的課程內容不同。');
    console.error('review/catalog.json 已過期，請執行 npm run review:build 後一併提交。');
    return 1;
  }
  if (upToDate) {
    console.log('review/catalog.json 沒有變動。');
  } else {
    writeFileSync(target, output, 'utf8');
    console.log('已寫入 review/catalog.json。');
  }
  return 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  process.exitCode = main();
}
