// 複習單位的判定規則：哪些小節納入複習、單位 id 如何組成、標題與標籤如何取得。
// 建目錄腳本（scripts/build-review-catalog.mjs）與瀏覽器端共用同一份，避免兩邊判定不一致。
// 純函式，Node 與瀏覽器皆可直接 import。

// 不列入複習的小節：課程地圖、來源標示、設定快照、系列總結。
export const SKIPPED = new Set([
  'gitlab/overview_mapping#roadmap',
  'gitlab/cicd_practice#wrap',
  'grpc/connection_lifecycle#wrap',
  'mkdocs/intro#roadmap',
  'mkdocs/structure_nav#snapshot',
  'mkdocs/dark_mode#wrap-up',
  'mkdocs/markdown_extensions#wrap-up',
  'mkdocs/code_blocks#recap',
  'mkdocs/gitlab_cicd#wrap-up',
  'mkdocs/operations#wrapup',
  'system_design/overview#plan',
  'system_design/overview#source'
]);

// GitHub Pages 也接受省略 .html 的網址。
const LESSON_PATH = /(?:^|\/)lessons\/([a-z0-9_]+)\/([^/.]+)(?:\.html)?$/i;

// 檔名 → slug：去掉資料夾前綴（cassandra_05_x）與編號（01_x），編號不放進 id，
// 課程重新排序時 id 才不會跟著變。
function slugOf(folder, file) {
  const base = file.toLowerCase();
  let slug = base.startsWith(`${folder}_`) ? base.slice(folder.length + 1) : base;
  slug = slug.replace(/^\d+_/, '');
  return slug || base;
}

export function parseLessonPath(path) {
  if (typeof path !== 'string' || !path) return null;
  let text = path.trim();
  const hash = text.indexOf('#');
  if (hash >= 0) text = text.slice(0, hash);
  const query = text.indexOf('?');
  if (query >= 0) text = text.slice(0, query);
  text = text.replace(/\\/g, '/').replace(/^[a-z][a-z0-9+.-]*:\/\/[^/]*/i, '');
  const match = LESSON_PATH.exec(text);
  if (!match) return null;
  const folder = match[1].toLowerCase();
  return { folder, slug: slugOf(folder, match[2]) };
}

export function kindOf(id) {
  return typeof id === 'string' && id.startsWith('cses/') ? 'problem' : 'section';
}

export function unitId(path, anchor) {
  const parsed = parseLessonPath(path);
  if (!parsed || !anchor) return null;
  if (parsed.folder === 'cses') {
    // 題目 id 只看題號，與章節無關。
    const number = /^p?(\d+)$/.exec(anchor);
    return number ? `cses/${number[1]}` : null;
  }
  return `${parsed.folder}/${parsed.slug}#${anchor}`;
}

export function isUnit(path, anchor, classNames = []) {
  if (!anchor || anchor === 'references') return false;
  const classes = Array.isArray(classNames) ? classNames : [];
  if (classes.includes('references')) return false;
  const parsed = parseLessonPath(path);
  if (!parsed) return false;
  if (parsed.folder === 'cses') return classes.includes('cses-problem');
  return !SKIPPED.has(unitId(path, anchor));
}

const DASH = /\s*[—–]\s*/;

export function splitEyebrow(text) {
  const parts = String(text ?? '').split('·').map((part) => part.replace(/\s+/g, ' ').trim());
  const label = parts[0].replace(DASH, ' ').trim();
  return { label, tags: parts.slice(1).filter(Boolean) };
}

export function unitTitle(h2Text, eyebrowText) {
  const heading = String(h2Text ?? '').replace(/\s+/g, ' ').trim();
  if (heading) return heading;
  const eyebrow = String(eyebrowText ?? '').replace(/\s+/g, ' ').trim();
  const stripped = eyebrow.replace(/^\d+\s*(?:[—–-]\s*|\s)/, '').trim();
  return stripped || eyebrow;
}
