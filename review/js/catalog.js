// 複習目錄：載入 review/catalog.json，建立 id → 單位的索引，並組出原文與各頁的網址。
// SITE_ROOT 由本檔自身位置推得，因此部署在子路徑（GitHub Pages 專案頁）或 file:// 下都能運作。

import { kindOf, unitId } from './units.js';

export const SITE_ROOT = new URL('../../', import.meta.url);

const PAGE_FILES = {
  overview: 'review/index.html',
  session: 'review/session.html',
  items: 'review/items.html',
  settings: 'review/settings.html'
};

export function indexCatalog(data) {
  const units = new Map();
  const seriesById = new Map();
  const series = [];

  for (const rawSeries of data?.series ?? []) {
    const entry = {
      id: rawSeries.id,
      category: rawSeries.category,
      name: rawSeries.name,
      accent: rawSeries.accent,
      kind: rawSeries.kind,
      folders: [...(rawSeries.folders ?? [])],
      questions: rawSeries.questions ?? null,
      lessons: [],
      units: []
    };
    for (const rawLesson of rawSeries.lessons ?? []) {
      const lesson = {
        n: rawLesson.n,
        title: rawLesson.title,
        path: rawLesson.path,
        series: entry,
        units: []
      };
      for (const rawUnit of rawLesson.units ?? []) {
        const id = unitId(lesson.path, rawUnit.anchor);
        if (!id) continue;
        const unit = {
          id,
          title: rawUnit.title,
          label: rawUnit.label,
          tags: [...(rawUnit.tags ?? [])],
          anchor: rawUnit.anchor,
          path: lesson.path,
          kind: kindOf(id),
          lesson,
          series: entry,
          order: entry.units.length
        };
        lesson.units.push(unit);
        entry.units.push(unit);
        units.set(id, unit);
      }
      entry.lessons.push(lesson);
    }
    series.push(entry);
    seriesById.set(entry.id, entry);
  }

  // 已從目錄移除的單位仍可能留有紀錄，依 id 的資料夾推回所屬系列。
  const seriesOf = (id) => {
    const unit = units.get(id);
    if (unit) return unit.series;
    if (typeof id !== 'string') return null;
    const folder = id.split('/')[0];
    return series.find((entry) => entry.folders.includes(folder)) ?? null;
  };

  return { series, units, seriesById, seriesOf };
}

let catalogPromise = null;

export function loadCatalog() {
  if (!catalogPromise) {
    catalogPromise = fetchJson(new URL('review/catalog.json', SITE_ROOT), '複習目錄')
      .then(indexCatalog)
      .catch((error) => {
        catalogPromise = null;
        throw error;
      });
  }
  return catalogPromise;
}

async function fetchJson(url, what) {
  let response;
  try {
    response = await fetch(url, { cache: 'no-cache' });
  } catch {
    throw new Error(`無法載入${what}，請檢查網路連線後重新整理頁面`);
  }
  if (!response.ok) throw new Error(`無法載入${what}（HTTP ${response.status}）`);
  try {
    return await response.json();
  } catch {
    throw new Error(`${what}的格式不正確`);
  }
}

const questionCache = new Map();

export function loadQuestions(series) {
  if (!series?.questions) return Promise.resolve(new Map());
  if (!questionCache.has(series.id)) {
    const url = new URL(`review/${series.questions}`, SITE_ROOT);
    const promise = fetchJson(url, '回想題')
      .then((data) => {
        const map = new Map();
        for (const [id, list] of Object.entries(data ?? {})) {
          if (Array.isArray(list)) map.set(id, list.filter((item) => typeof item === 'string'));
        }
        return map;
      })
      .catch(() => {
        // 回想題只是輔助，失敗時不快取，下次再試。
        questionCache.delete(series.id);
        return new Map();
      });
    questionCache.set(series.id, promise);
  }
  return questionCache.get(series.id);
}

export function lessonUrl(lesson) {
  return new URL(lesson.path, SITE_ROOT).href;
}

export function unitUrl(unit) {
  // 單位 id 以外的 anchor 也一律編碼，避免特殊字元截斷 fragment。
  return `${lessonUrl(unit)}#${encodeURIComponent(unit.anchor)}`;
}

export function pageUrl(page, params = {}) {
  const file = PAGE_FILES[page];
  if (!file) throw new Error(`未知的頁面：${page}`);
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params ?? {})) {
    if (value === null || value === undefined || value === '') continue;
    query.set(key, String(value));
  }
  const text = query.toString();
  return new URL(file, SITE_ROOT).href + (text ? `?${text}` : '');
}
