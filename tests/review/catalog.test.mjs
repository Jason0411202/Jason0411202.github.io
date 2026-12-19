import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { afterEach, test } from 'node:test';
import {
  SITE_ROOT, indexCatalog, lessonUrl, loadCatalog, loadQuestions, pageUrl, unitUrl
} from '../../review/js/catalog.js';
import {
  buildCatalog, decodeEntities, diffIds, extractIndexData, extractSections, main,
  parseLessonHtml, serializeCatalog, unitIdsOf
} from '../../scripts/build-review-catalog.mjs';

const sample = () => ({
  series: [
    {
      id: 'system-design',
      category: '系統設計',
      name: '系統設計',
      accent: '#4f46e5',
      kind: 'section',
      folders: ['system_design'],
      questions: 'questions/system-design.json',
      lessons: [
        {
          n: '02',
          title: '衡量系統',
          path: 'lessons/system_design/system_design_02_metrics.html',
          units: [
            { anchor: 'perf-vs-scale', title: '兩種慢', label: '01 Performance vs Scalability' },
            { anchor: 'latency-numbers', title: 'Latency numbers', label: '03 延遲的數量級' }
          ]
        },
        {
          n: '03',
          title: '單機起步',
          path: 'lessons/system_design/system_design_03_single_server.html',
          units: [{ anchor: 'dns', title: 'DNS', label: '02 DNS' }]
        }
      ]
    },
    {
      id: 'cses',
      category: 'CSES',
      name: 'CSES 題解',
      accent: '#db2777',
      kind: 'problem',
      folders: ['cses'],
      questions: null,
      lessons: [
        {
          n: '01',
          title: '入門題',
          path: 'lessons/cses/cses_01_introductory.html',
          units: [{ anchor: 'p1068', title: 'Weird Algorithm', label: '第 01 題', tags: ['模擬'] }]
        }
      ]
    }
  ]
});

test('SITE_ROOT 是網站根目錄，載入時不丟例外', () => {
  assert.ok(SITE_ROOT instanceof URL);
  assert.ok(SITE_ROOT.href.endsWith('/'));
  assert.ok(new URL('review/js/catalog.js', SITE_ROOT).href.endsWith('/review/js/catalog.js'));
});

test('indexCatalog：建立索引與關聯', () => {
  const catalog = indexCatalog(sample());
  assert.equal(catalog.series.length, 2);
  assert.equal(catalog.units.size, 4);
  const unit = catalog.units.get('system_design/metrics#latency-numbers');
  assert.equal(unit.order, 1);
  assert.equal(unit.kind, 'section');
  assert.equal(unit.series.id, 'system-design');
  assert.equal(unit.lesson.n, '02');
  assert.equal(unit.path, 'lessons/system_design/system_design_02_metrics.html');
  assert.deepEqual(unit.tags, []);
  // order 是系列內的順序，跨 lesson 連續
  assert.equal(catalog.units.get('system_design/single_server#dns').order, 2);
  assert.equal(catalog.seriesById.get('cses').units.length, 1);
  const problem = catalog.units.get('cses/1068');
  assert.equal(problem.kind, 'problem');
  assert.deepEqual(problem.tags, ['模擬']);
  assert.equal(problem.order, 0);
  assert.equal(catalog.seriesById.get('system-design').lessons[0].units.length, 2);
});

test('indexCatalog：不改動傳入的資料，重複呼叫互不影響', () => {
  const data = sample();
  const snapshot = JSON.stringify(data);
  const first = indexCatalog(data);
  const second = indexCatalog(data);
  assert.equal(JSON.stringify(data), snapshot);
  assert.notEqual(first.units.get('cses/1068'), second.units.get('cses/1068'));
  assert.equal(second.units.size, 4);
  first.series[0].folders.push('x');
  assert.deepEqual(data.series[0].folders, ['system_design']);
});

test('indexCatalog：空資料', () => {
  assert.equal(indexCatalog({}).units.size, 0);
  assert.equal(indexCatalog({ series: [] }).series.length, 0);
});

test('seriesOf：目錄內、已移除單位、未知', () => {
  const catalog = indexCatalog(sample());
  assert.equal(catalog.seriesOf('cses/1068').id, 'cses');
  assert.equal(catalog.seriesOf('system_design/metrics#latency-numbers').id, 'system-design');
  assert.equal(catalog.seriesOf('system_design/removed_lesson#gone').id, 'system-design');
  assert.equal(catalog.seriesOf('cses/9999').id, 'cses');
  assert.equal(catalog.seriesOf('unknown/x#y'), null);
  assert.equal(catalog.seriesOf(''), null);
  assert.equal(catalog.seriesOf(undefined), null);
});

test('unitUrl 與 lessonUrl', () => {
  const catalog = indexCatalog(sample());
  const unit = catalog.units.get('system_design/metrics#latency-numbers');
  const url = new URL(unitUrl(unit));
  assert.ok(url.pathname.endsWith('/lessons/system_design/system_design_02_metrics.html'));
  assert.equal(url.hash, '#latency-numbers');
  assert.equal(lessonUrl(unit.lesson), unitUrl(unit).split('#')[0]);
  assert.ok(unitUrl({ path: 'lessons/x/y.html', anchor: 'a b#c/d' }).endsWith('#a%20b%23c%2Fd'));
});

test('pageUrl：頁面、參數編碼與空值略過', () => {
  assert.ok(pageUrl('overview').endsWith('/review/index.html'));
  assert.ok(pageUrl('session').endsWith('/review/session.html'));
  assert.ok(pageUrl('items').endsWith('/review/items.html'));
  assert.ok(pageUrl('settings').endsWith('/review/settings.html'));
  assert.throws(() => pageUrl('nope'));

  const url = new URL(pageUrl('items', { unit: 'system_design/metrics#latency-numbers', series: 'cses', a: null, b: undefined, c: '' }));
  assert.equal(url.searchParams.get('unit'), 'system_design/metrics#latency-numbers');
  assert.equal(url.hash, '');
  assert.ok(url.search.includes('unit=system_design%2Fmetrics%23latency-numbers'));
  assert.equal(url.searchParams.get('series'), 'cses');
  assert.equal(url.searchParams.has('a'), false);
  assert.equal(url.searchParams.has('b'), false);
  assert.equal(url.searchParams.has('c'), false);
  assert.equal(pageUrl('session', { x: null }), pageUrl('session'));
  assert.equal(new URL(pageUrl('session', { n: 0 })).searchParams.get('n'), '0');
});

const realFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = realFetch; });

test('loadCatalog：快取成功結果，失敗後下次重試', async () => {
  let calls = 0;
  let fail = true;
  globalThis.fetch = async (url, options) => {
    calls += 1;
    assert.equal(options.cache, 'no-cache');
    assert.ok(String(url).endsWith('/review/catalog.json'));
    if (fail) throw new TypeError('offline');
    return { ok: true, status: 200, json: async () => sample() };
  };
  await assert.rejects(loadCatalog(), /複習目錄/);
  fail = false;
  const catalog = await loadCatalog();
  assert.equal(catalog.units.size, 4);
  assert.equal(await loadCatalog(), catalog);
  assert.equal(calls, 2);
});

test('loadQuestions：沒有題庫回空 Map，失敗也回空 Map', async () => {
  let calls = 0;
  globalThis.fetch = async () => { calls += 1; throw new Error('boom'); };
  assert.equal((await loadQuestions({ id: 'cses', questions: null })).size, 0);
  assert.equal(calls, 0);
  assert.equal((await loadQuestions({ id: 'qa', questions: 'questions/qa.json' })).size, 0);

  globalThis.fetch = async (url) => {
    assert.ok(String(url).endsWith('/review/questions/qa.json'));
    return { ok: true, status: 200, json: async () => ({ 'a/b#c': ['問題一', 3, '問題二'], 'bad/x#y': 'no' }) };
  };
  const map = await loadQuestions({ id: 'qa', questions: 'questions/qa.json' });
  assert.deepEqual(map.get('a/b#c'), ['問題一', '問題二']);
  assert.equal(map.has('bad/x#y'), false);
});

// ---------- 建目錄腳本 ----------

test('extractIndexData：找不到錨點時丟出清楚的訊息', () => {
  assert.throws(() => extractIndexData('<html></html>'), /找不到課程清單的錨點/);
  assert.throws(
    () => extractIndexData("const COURSE_DATE = '1';\nconst posts = [];\nconst postContainer = 1;"),
    /找不到課程清單的錨點/
  );
});

test('extractIndexData：允許 BOM，並取得 posts 與 seriesMeta', () => {
  const html = `\uFEFF<script>
const COURSE_DATE = '2026-01-01';
const lessons = [{ n: '01', file: 'lessons/a/b.html', title: 'T' }];
const posts = lessons.map((l) => ({ title: l.title, href: l.file, category: 'X', series: \`第 \${l.n} / 1 堂\` }));
const postContainer = null;
const seriesMeta = {
  'X': { label: 'X', short: 'X Y', accent: '#fff' }
};
</script>`;
  const { posts, seriesMeta } = extractIndexData(html);
  assert.equal(posts[0].href, 'lessons/a/b.html');
  assert.equal(seriesMeta.X.short, 'X Y');
});

test('extractSections：只取 lesson-article 的直接子 section', () => {
  const html = `<section id="outside"><span class="section-eyebrow">00</span></section>
<article class="lesson-article">
  <!-- <section id="commented"> -->
  <header><section id="in-header"></section></header>
  <section id="a"><span class="section-eyebrow">01 — A</span><h2>標題 <code>x &lt; y</code></h2>
    <script>const s = '<section id="fake">';</script>
    <p>文字<br>換行<img src="x.png">
    <section id="nested"></section>
  </section>
  <section class="references"><h2>參考</h2></section>
  <section id="b" class="cses-problem extra"><span class="section-eyebrow">第 01 題 · 貪心</span></section>
</article>
<section id="after"></section>`;
  const { hasArticle, sections } = extractSections(html);
  assert.equal(hasArticle, true);
  assert.deepEqual(sections.map((s) => s.id), ['a', '', 'b']);
  assert.deepEqual(sections[2].classes, ['cses-problem', 'extra']);
});

test('parseLessonHtml：標題去 tag 並還原 entity，沒有 h2 時用 eyebrow', () => {
  const html = `<article class="lesson-article">
  <section id="a"><span class="section-eyebrow">01 — A</span><h2>標題 <code>x &lt; y</code> &amp;  更多</h2></section>
  <section id="no-heading"><span class="section-eyebrow">02 — 定義 proto</span><h3>Step 1</h3></section>
  <section id="roadmap"><span class="section-eyebrow">00 — 地圖</span><h2>課程地圖</h2></section>
  <section class="references"><h2>參考</h2></section>
</article>`;
  const result = parseLessonHtml(html, 'lessons/mkdocs/mkdocs_01_intro.html');
  assert.deepEqual(result.units.map((u) => [u.id, u.title, u.label]), [
    ['mkdocs/intro#a', '標題 x < y & 更多', '01 A'],
    ['mkdocs/intro#no-heading', '定義 proto', '02 定義 proto']
  ]);
  assert.deepEqual(result.skipped, ['mkdocs/intro#roadmap']);
});

test('parseLessonHtml：沒有 lesson-article 的頁面沒有單位', () => {
  const result = parseLessonHtml('<main><section id="x"><h2>X</h2></section></main>', 'lessons/claude_code/01_claude_code_intro.html');
  assert.equal(result.hasArticle, false);
  assert.equal(result.units.length, 0);
});

test('decodeEntities：數字與具名 entity，未知的保持原樣', () => {
  assert.equal(decodeEntities('&lt;a&gt; &amp; &#39;x&#39; &#x4e2d; &nbsp;&unknown;'), "<a> & 'x' 中  &unknown;");
});

test('serializeCatalog：輸出穩定，每個 unit 一行', () => {
  const data = sample();
  const text = serializeCatalog(data);
  assert.equal(text, serializeCatalog(JSON.parse(text)));
  assert.deepEqual(JSON.parse(text), data);
  assert.ok(text.endsWith('\n'));
  assert.ok(!text.includes('\r'));
  const unitLines = text.split('\n').filter((line) => line.includes('"anchor"'));
  assert.equal(unitLines.length, 4);
  assert.ok(unitLines.every((line) => line.trim().startsWith('{') && /[}],?$/.test(line)));
});

test('diffIds：新增與消失', () => {
  assert.deepEqual(diffIds(['a', 'b'], ['b', 'c']), { added: ['c'], removed: ['a'] });
  assert.deepEqual(unitIdsOf(sample()).slice(0, 2), [
    'system_design/metrics#perf-vs-scale',
    'system_design/metrics#latency-numbers'
  ]);
});

test('整合：實際 repo 的目錄 id 不重複、title 不為空', () => {
  const { catalog } = buildCatalog();
  const ids = unitIdsOf(catalog);
  assert.ok(ids.length > 0);
  assert.equal(new Set(ids).size, ids.length);
  for (const series of catalog.series) {
    assert.ok(series.id && series.lessons.length > 0, series.id);
    for (const lesson of series.lessons) {
      assert.ok(lesson.units.length > 0, lesson.path);
      for (const unit of lesson.units) {
        assert.ok(unit.title.trim() !== '', `${lesson.path}#${unit.anchor}`);
        assert.ok(unit.label.trim() !== '', `${lesson.path}#${unit.anchor}`);
        if (series.kind === 'problem') assert.ok(Array.isArray(unit.tags));
      }
    }
  }
  assert.ok(ids.every((id) => /^[a-z0-9_]+\/[A-Za-z0-9_.#-]+$/.test(id) && id.length <= 160));
  // 產生的目錄能被前端模組完整索引
  assert.equal(indexCatalog(catalog).units.size, ids.length);
});

// ---------- 命令列行為（用暫存的小型網站） ----------

function withSite(files, run) {
  const root = mkdtempSync(path.join(tmpdir(), 'review-catalog-'));
  const log = console.log;
  const error = console.error;
  console.log = () => {};
  console.error = () => {};
  try {
    for (const [name, content] of Object.entries(files)) {
      const file = path.join(root, ...name.split('/'));
      mkdirSync(path.dirname(file), { recursive: true });
      writeFileSync(file, content);
    }
    return run(root);
  } finally {
    console.log = log;
    console.error = error;
    rmSync(root, { recursive: true, force: true });
  }
}

const miniIndex = (href) => `<script>
const COURSE_DATE = '2026-01-01';
const posts = [
  { title: 'T', href: '${href}', category: 'Demo', series: '第 1 / 1 堂' }
];
const postContainer = null;
const seriesMeta = {
  'Demo': { label: 'Demo', short: 'Demo Series', accent: '#123456' }
};
</script>`;
const miniLesson = (anchor) => `<article class="lesson-article"><section id="${anchor}"><span class="section-eyebrow">01 — X</span><h2>標題</h2></section></article>`;

test('main：找不到錨點時回傳非零且不寫檔', () => {
  withSite({ 'index.html': '<html></html>' }, (root) => {
    assert.notEqual(main([], root), 0);
    assert.throws(() => readFileSync(path.join(root, 'review', 'catalog.json')));
  });
});

test('main：寫入後 --check 為最新，課程變動後 --check 回傳 1 且不寫檔', () => {
  const lesson = 'lessons/demo/demo_01_x.html';
  withSite({ 'index.html': miniIndex(lesson), [lesson]: miniLesson('one'), 'review/placeholder.txt': '' }, (root) => {
    const target = path.join(root, 'review', 'catalog.json');
    assert.equal(main(['--check'], root), 1);
    assert.equal(main([], root), 0);
    const first = readFileSync(target, 'utf8');
    assert.equal(main(['--check'], root), 0);
    assert.equal(main([], root), 0);
    assert.equal(readFileSync(target, 'utf8'), first);
    assert.equal(JSON.parse(first).series[0].id, 'demo-series');

    writeFileSync(path.join(root, ...lesson.split('/')), miniLesson('two'));
    assert.equal(main(['--check'], root), 1);
    assert.equal(readFileSync(target, 'utf8'), first);
    assert.equal(main([], root), 0);
    assert.ok(readFileSync(target, 'utf8').includes('"two"'));
  });
});

test('buildCatalog：同一個單位 id 出現兩次視為錯誤', () => {
  const lesson = 'lessons/demo/demo_01_x.html';
  const dup = '<article class="lesson-article"><section id="a"><span class="section-eyebrow">01 — X</span><h2>A</h2></section><section id="a"><span class="section-eyebrow">02 — Y</span><h2>B</h2></section></article>';
  withSite({ 'index.html': miniIndex(lesson), [lesson]: dup }, (root) => {
    assert.throws(() => buildCatalog(root), /單位 id 重複/);
    assert.notEqual(main([], root), 0);
  });
});
