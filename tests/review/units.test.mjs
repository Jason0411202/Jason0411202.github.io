import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
  SKIPPED, isUnit, kindOf, parseLessonPath, splitEyebrow, unitId, unitTitle
} from '../../review/js/units.js';

test('parseLessonPath：相對、絕對、完整網址與非課程路徑', () => {
  const expected = { folder: 'system_design', slug: 'metrics' };
  const file = 'lessons/system_design/system_design_02_metrics.html';
  assert.deepEqual(parseLessonPath(file), expected);
  assert.deepEqual(parseLessonPath(`./${file}`), expected);
  assert.deepEqual(parseLessonPath(`../${file}`), expected);
  assert.deepEqual(parseLessonPath(`/${file}`), expected);
  assert.deepEqual(parseLessonPath(`/Jason0411202.github.io/${file}`), expected);
  assert.deepEqual(parseLessonPath(`https://jason0411202.github.io/${file}`), expected);
  assert.deepEqual(parseLessonPath(`file:///C:/site/${file}`), expected);
  assert.deepEqual(parseLessonPath('/lessons/system_design/system_design_02_metrics'), expected, '省略 .html 的網址');
  assert.deepEqual(parseLessonPath(`C:\\site\\${file.replaceAll('/', '\\')}`), expected);
});

test('parseLessonPath：忽略 query 與 hash', () => {
  const expected = { folder: 'system_design', slug: 'metrics' };
  const file = 'lessons/system_design/system_design_02_metrics.html';
  assert.deepEqual(parseLessonPath(`${file}#latency-numbers`), expected);
  assert.deepEqual(parseLessonPath(`${file}?x=1`), expected);
  assert.deepEqual(parseLessonPath(`${file}?x=1#a`), expected);
  assert.deepEqual(parseLessonPath(`${file}#a?b=lessons/x/y.html`), expected);
});

test('parseLessonPath：非課程路徑回傳 null', () => {
  for (const value of [
    '', null, undefined, 42, 'index.html', 'review/index.html', 'lessons/_shared.css',
    'lessons/cses/cses.css', 'lessons/system_design/', 'lessons/a.html', 'lessons/x/y.txt',
    'https://example.com/lessons/'
  ]) {
    assert.equal(parseLessonPath(value), null, String(value));
  }
});

test('parseLessonPath：各系列檔名的 slug 推導', () => {
  const cases = {
    'lessons/opensource/01_git_daily.html': ['opensource', 'git_daily'],
    'lessons/cassandra/cassandra_05_v5_features.html': ['cassandra', 'v5_features'],
    'lessons/system_design/system_design_02_metrics.html': ['system_design', 'metrics'],
    'lessons/grpc/grpc_03_unary_rpc.html': ['grpc', 'unary_rpc'],
    'lessons/gitlab/gitlab_01_overview_mapping.html': ['gitlab', 'overview_mapping'],
    'lessons/mkdocs/mkdocs_14_gitlab_cicd.html': ['mkdocs', 'gitlab_cicd'],
    'lessons/devops/01_azure_devops.html': ['devops', 'azure_devops'],
    'lessons/azure_devops/01_azure_overview.html': ['azure_devops', 'azure_overview'],
    'lessons/codex_cli/01_codex_cli_weak_model.html': ['codex_cli', 'codex_cli_weak_model'],
    'lessons/cses/cses_01_introductory.html': ['cses', 'introductory']
  };
  for (const [path, [folder, slug]] of Object.entries(cases)) {
    assert.deepEqual(parseLessonPath(path), { folder, slug }, path);
  }
});

test('slug 不含編號：課程重新排序後 id 不變', () => {
  assert.equal(
    unitId('lessons/grpc/grpc_03_unary_rpc.html', 'proto'),
    unitId('lessons/grpc/grpc_07_unary_rpc.html', 'proto')
  );
});

test('unitId：概念小節與 CSES 題目', () => {
  assert.equal(
    unitId('lessons/system_design/system_design_02_metrics.html', 'latency-numbers'),
    'system_design/metrics#latency-numbers'
  );
  assert.equal(unitId('lessons/opensource/01_git_daily.html', 'stash'), 'opensource/git_daily#stash');
  assert.equal(unitId('lessons/cses/cses_01_introductory.html', 'p1068'), 'cses/1068');
  assert.equal(unitId('lessons/cses/cses_07_mathematics.html', 'techniques'), null);
  assert.equal(unitId('lessons/grpc/grpc_03_unary_rpc.html', ''), null);
  assert.equal(unitId('index.html', 'x'), null);
});

test('kindOf：cses/ 開頭是 problem', () => {
  assert.equal(kindOf('cses/1068'), 'problem');
  assert.equal(kindOf('system_design/metrics#x'), 'section');
});

test('SKIPPED 共 12 個', () => {
  assert.equal(SKIPPED.size, 12);
});

test('isUnit：排除 references、空 anchor、SKIPPED', () => {
  const path = 'lessons/mkdocs/mkdocs_01_intro.html';
  assert.equal(isUnit(path, 'docs-as-code', []), true);
  assert.equal(isUnit(path, 'docs-as-code', ['section']), true);
  assert.equal(isUnit(path, '', []), false);
  assert.equal(isUnit(path, undefined, []), false);
  assert.equal(isUnit(path, 'references', []), false);
  assert.equal(isUnit(path, 'something', ['references']), false);
  assert.equal(isUnit(path, 'roadmap', []), false);
  assert.equal(isUnit('lessons/system_design/system_design_01_overview.html', 'source', []), false);
  assert.equal(isUnit('lessons/system_design/system_design_01_overview.html', 'what', []), true);
  // SKIPPED 以 slug 比對，不同系列的同名 anchor 不受影響
  assert.equal(isUnit('lessons/gitlab/gitlab_01_overview_mapping.html', 'roadmap', []), false);
  assert.equal(isUnit('lessons/opensource/01_git_daily.html', 'roadmap', []), true);
});

test('isUnit：CSES 只有 cses-problem 才是單位', () => {
  const path = 'lessons/cses/cses_01_introductory.html';
  assert.equal(isUnit(path, 'p1068', ['cses-problem']), true);
  assert.equal(isUnit(path, 'techniques', ['cses-techniques']), false);
  assert.equal(isUnit(path, 'templates', ['cses-templates']), false);
  assert.equal(isUnit(path, 'p1068', []), false);
  assert.equal(isUnit(path, 'p1068', ['cses-problem', 'references']), false);
});

test('isUnit：非課程路徑不是單位', () => {
  assert.equal(isUnit('index.html', 'x', []), false);
});

test('splitEyebrow：概念小節', () => {
  assert.deepEqual(splitEyebrow('03 — 延遲的數量級'), { label: '03 延遲的數量級', tags: [] });
  assert.deepEqual(splitEyebrow('01 — Performance vs Scalability'), { label: '01 Performance vs Scalability', tags: [] });
  assert.deepEqual(splitEyebrow('  02 —   定義 proto '), { label: '02 定義 proto', tags: [] });
  assert.deepEqual(splitEyebrow(''), { label: '', tags: [] });
  assert.deepEqual(splitEyebrow(undefined), { label: '', tags: [] });
});

test('splitEyebrow：CSES 題目', () => {
  assert.deepEqual(splitEyebrow('第 06 題 · 數學 · 找規律'), { label: '第 06 題', tags: ['數學', '找規律'] });
  assert.deepEqual(splitEyebrow('第 01 題 · 模擬'), { label: '第 01 題', tags: ['模擬'] });
  assert.deepEqual(splitEyebrow('第 02 題'), { label: '第 02 題', tags: [] });
  assert.deepEqual(splitEyebrow('第 02 題 ·  · 貪心'), { label: '第 02 題', tags: ['貪心'] });
});

test('unitTitle：優先用 h2，沒有時用去掉編號的 eyebrow', () => {
  assert.equal(unitTitle('  兩種慢：performance 與 scalability ', '01 — Performance'), '兩種慢：performance 與 scalability');
  assert.equal(unitTitle('', '02 — 定義 proto'), '定義 proto');
  assert.equal(unitTitle(undefined, '02 — 定義 proto'), '定義 proto');
  assert.equal(unitTitle('', '06 跑起來'), '跑起來');
  assert.equal(unitTitle('', '07 — 跑 起來'), '跑 起來');
  assert.equal(unitTitle('', ''), '');
});
