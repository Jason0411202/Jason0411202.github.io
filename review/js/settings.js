/* ============================================================
 * 複習中心 — 設定頁
 * 評分與顯示選項、紀錄的匯出與匯入、清除全部紀錄。
 * 紀錄只存在這個瀏覽器，匯出是唯一的備份方式，因此匯入一律先顯示摘要再由使用者決定。
 * ============================================================ */
import { $, $$, confirmDialog, openDialog, toast } from './ui.js';
import {
  clearRecords,
  exportBackup,
  getRecords,
  getSettings,
  getUi,
  importBackup,
  onStoreChange,
  parseBackup,
  restoreRecords,
  updateSettings,
  updateUi
} from './store.js';
import { toDateString } from './dates.js';

const MAX_FILE_BYTES = 20 * 1024 * 1024;
const OPTION_LABELS = {
  auto_score: 'CSES 自動推估分數',
  hide_tags: '隱藏 CSES 標籤',
  show_launcher: '在文章頁顯示複習按鈕'
};

const fail = (error) => toast(error?.message || String(error), { type: 'error' });

/* ─────────── 評分與顯示 ─────────── */

function syncOptions() {
  const settings = getSettings();
  for (const input of $$('[data-setting]')) input.checked = settings[input.dataset.setting];
}

function bindOptions() {
  $('#options').addEventListener('change', (event) => {
    const input = event.target.closest('[data-setting]');
    if (!input) return;
    const key = input.dataset.setting;
    try {
      updateSettings({ [key]: input.checked });
      toast(`已儲存：${OPTION_LABELS[key]}已${input.checked ? '開啟' : '關閉'}`);
    } catch (error) {
      input.checked = !input.checked;
      fail(error);
    }
  });
}

/* ─────────── 備份 ─────────── */

const pad = (n) => String(n).padStart(2, '0');

function formatDate(value) {
  if (typeof value !== 'string') return '';
  const day = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value);
  if (day) return `${day[1]}/${Number(day[2])}/${Number(day[3])}`;
  const time = new Date(value);
  return Number.isNaN(time.getTime()) ? '' : `${time.getFullYear()}/${time.getMonth() + 1}/${time.getDate()}`;
}

function formatDateTime(value) {
  const time = new Date(value);
  if (!value || Number.isNaN(time.getTime())) return '未記載';
  return `${time.getFullYear()}/${time.getMonth() + 1}/${time.getDate()} ${pad(time.getHours())}:${pad(time.getMinutes())}`;
}

const countRatings = (records) => Object.values(records).reduce((sum, record) => sum + record.ratings.length, 0);

function syncBackup() {
  const records = getRecords();
  const count = Object.keys(records).length;
  $('#stat-records').textContent = `${count} 筆`;
  $('#stat-ratings').textContent = `${countRatings(records)} 次`;
  $('#stat-export').textContent = formatDate(getUi().last_export) || '尚未匯出';
  $('#clear-btn').disabled = count === 0;
}

function exportFile() {
  const now = new Date();
  const data = exportBackup(now);
  const date = toDateString(now);
  const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = `lesson-review-backup-${date}.json`;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
  try {
    updateUi({ last_export: date });
  } catch { /* 檔案已經下載，記錄日期失敗不影響備份 */ }
  toast(`已匯出 ${Object.keys(data.records).length} 筆紀錄`);
}

function showImportError(reason) {
  return openDialog({
    title: '無法匯入',
    message: `${reason}。請選擇由本頁「匯出備份」產生的檔案。目前的紀錄沒有變動。`,
    buttons: [{ value: 'ok', label: '關閉', kind: 'primary', autofocus: true }]
  });
}

function summaryContent(parsed, currentCount) {
  const { summary } = parsed;
  const box = document.createElement('div');
  box.className = 'rv-import-summary';
  const list = document.createElement('ul');
  const lines = [
    `備份內容：${summary.recordCount} 筆紀錄，${summary.ratingCount} 次評分`,
    `匯出時間：${formatDateTime(summary.exportedAt)}`,
    summary.skipped ? `略過 ${summary.skipped} 筆無法使用的資料` : '',
    `目前紀錄：${currentCount} 筆`
  ].filter(Boolean);
  for (const line of lines) {
    const item = document.createElement('li');
    item.textContent = line;
    list.append(item);
  }
  const note = document.createElement('p');
  note.textContent = '合併：保留目前紀錄，並加入備份裡的評分。取代：以備份內容覆蓋目前全部紀錄' +
    (parsed.settings ? '與設定。' : '。');
  box.append(list, note);
  return box;
}

const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

function undoImport(snapshot) {
  try {
    importBackup(parseBackup(snapshot), { mode: 'replace' });
    toast('已還原為匯入前的紀錄');
  } catch (error) {
    fail(error);
  }
}

function applyImport(parsed, mode) {
  const before = getRecords();
  const snapshot = exportBackup(new Date());
  let result;
  try {
    result = importBackup(parsed, { mode });
  } catch (error) {
    fail(error);
    return;
  }
  const after = getRecords();
  const changed = Object.keys(after).filter((id) => !same(before[id], after[id]));
  if (mode === 'merge' && !changed.length) {
    toast('備份沒有新的評分，紀錄維持不變');
    return;
  }
  const added = changed.filter((id) => !Object.hasOwn(before, id)).length;
  const message = mode === 'merge'
    ? `已合併：新增 ${added} 筆，更新 ${changed.length - added} 筆，目前共 ${result.recordCount} 筆紀錄`
    : `已取代：目前共 ${result.recordCount} 筆紀錄`;
  toast(message, { action: { label: '復原', onClick: () => undoImport(snapshot) } });
}

async function onFileChosen() {
  const input = $('#import-file');
  const file = input.files?.[0];
  // 清空後，連續選同一個檔案也會再次觸發 change。
  input.value = '';
  if (!file) return;
  if (file.size === 0) return void showImportError('檔案是空的');
  if (file.size > MAX_FILE_BYTES) return void showImportError('檔案超過 20 MB，不是複習紀錄的備份');
  let text;
  try {
    text = await file.text();
  } catch {
    return void showImportError('無法讀取這個檔案');
  }
  text = text.replace(/^\uFEFF/, '');
  if (!text.trim()) return void showImportError('檔案是空的');
  let parsed;
  try {
    parsed = parseBackup(text);
  } catch (error) {
    return void showImportError(error.message);
  }
  const choice = await openDialog({
    title: '匯入備份',
    message: `檔案：${file.name}`,
    content: summaryContent(parsed, Object.keys(getRecords()).length),
    buttons: [
      { value: 'cancel', label: '取消' },
      { value: 'replace', label: '取代', kind: 'danger' },
      { value: 'merge', label: '合併（建議）', kind: 'primary', autofocus: true }
    ]
  });
  if (choice === 'merge' || choice === 'replace') applyImport(parsed, choice);
  else toast('已取消匯入，紀錄沒有變動');
}

async function clearAll() {
  const count = Object.keys(getRecords()).length;
  if (!count) return;
  const ok = await confirmDialog({
    title: '清除所有紀錄',
    message: `將刪除全部 ${count} 筆紀錄與評分歷史，設定會保留。建議先匯出備份。`,
    confirmText: '清除',
    danger: true
  });
  if (!ok) return;
  let removed;
  try {
    removed = clearRecords();
  } catch (error) {
    fail(error);
    return;
  }
  toast(`已清除 ${Object.keys(removed).length} 筆紀錄`, {
    action: {
      label: '復原',
      onClick: () => {
        try {
          restoreRecords(removed);
          toast('已復原紀錄');
        } catch (error) {
          fail(error);
        }
      }
    }
  });
}

function bindBackup() {
  $('#export-btn').addEventListener('click', () => {
    try {
      exportFile();
    } catch (error) {
      fail(error);
    }
  });
  $('#import-btn').addEventListener('click', () => $('#import-file').click());
  $('#import-file').addEventListener('change', () => void onFileChosen());
  $('#clear-btn').addEventListener('click', () => void clearAll());
}

/* ─────────── 起始 ─────────── */

function syncAll() {
  syncOptions();
  syncBackup();
}

bindOptions();
bindBackup();
syncAll();
onStoreChange(() => syncAll());
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'visible') syncAll();
});
window.addEventListener('pageshow', (event) => {
  if (event.persisted) syncAll();
});
