// 在電腦上開小屋網頁：網頁直接讀 web/pet_test.html，資料轉給板子。
// 改網頁只要重新整理，不用重燒板子。
// 用法：node scripts/pet-proxy.cjs [板子IP] [埠]，然後開 http://localhost:8080/
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const board = process.argv[2] || '172.20.10.2';
const port = Number(process.argv[3] || 8080);
const page = path.join(__dirname, '..', 'web', 'pet_test.html');

http.createServer((req, res) => {
  if (req.method === 'GET' && (req.url === '/' || req.url === '/pet_test.html')) {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
    res.end(fs.readFileSync(page));
    return;
  }
  if (req.method === 'POST' && req.url.startsWith('/api/')) {
    const chunks = [];
    req.on('data', c => chunks.push(c));
    req.on('end', () => {
      const body = Buffer.concat(chunks);
      const up = http.request({ host: board, port: 80, path: req.url, method: 'POST', timeout: 2000,
        headers: { 'X-StudyBuddy': '1', 'Content-Length': body.length } }, r => {
        res.writeHead(r.statusCode, { 'Content-Type': r.headers['content-type'] || 'text/plain', 'Cache-Control': 'no-store' });
        r.pipe(res);
      });
      up.on('timeout', () => up.destroy(new Error('timeout')));
      up.on('error', () => { if (!res.headersSent) res.writeHead(502); res.end(); });
      up.end(body);
    });
    return;
  }
  res.writeHead(404); res.end();
}).listen(port, '127.0.0.1', () => console.log(`小屋網頁 http://localhost:${port}/ ，資料來自板子 ${board}`));
