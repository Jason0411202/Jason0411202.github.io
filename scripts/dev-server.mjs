// 本機預覽：npm run dev，開啟 http://127.0.0.1:4173/
// 靜態檔案直接讀取、不快取；review/catalog.json 每次請求時從文章產生，改完文章重新整理即可。

import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { buildCatalog } from './build-review-catalog.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.argv[2]) || 4173;
const TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png'
};

async function load(pathname) {
  if (pathname === '/review/catalog.json') return { type: TYPES['.json'], body: JSON.stringify(buildCatalog(ROOT).catalog) };
  let file = path.join(ROOT, path.normalize(pathname));
  if (!file.startsWith(ROOT)) throw Object.assign(new Error('超出網站根目錄'), { code: 'ENOENT' });
  if ((await stat(file)).isDirectory()) file = path.join(file, 'index.html');
  return { type: TYPES[path.extname(file)] ?? 'application/octet-stream', body: await readFile(file) };
}

createServer(async (request, response) => {
  try {
    const { type, body } = await load(decodeURIComponent(new URL(request.url, 'http://localhost').pathname));
    response.writeHead(200, { 'content-type': type, 'cache-control': 'no-store' }).end(body);
  } catch (error) {
    const missing = error.code === 'ENOENT';
    if (!missing) console.error(error.message);
    response.writeHead(missing ? 404 : 500, { 'content-type': 'text/plain; charset=utf-8' }).end(missing ? '404' : error.message);
  }
}).listen(PORT, '127.0.0.1', () => console.log(`http://127.0.0.1:${PORT}/`));
