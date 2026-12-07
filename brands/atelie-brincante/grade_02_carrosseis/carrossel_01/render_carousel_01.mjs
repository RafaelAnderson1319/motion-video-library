import { spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';

const DIR = String.raw`C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library\brands\atelie-brincante\grade_02_carrosseis\carrossel_01`;
const CHROME = String.raw`C:\Program Files\Google\Chrome\Application\chrome.exe`;
const DEBUG_PORT = 9353;
const W = 3240, H = 1350;

const mime = { '.html': 'text/html; charset=utf-8', '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml' };
const server = http.createServer((req, res) => {
  const u = decodeURIComponent((req.url || '/').split('?')[0]);
  const f = path.join(DIR, u === '/' ? 'carousel_01.html' : u);
  if (!fs.existsSync(f)) { res.writeHead(404); res.end('Not found'); return; }
  res.writeHead(200, { 'Content-Type': mime[path.extname(f).toLowerCase()] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const pageUrl = `http://127.0.0.1:${server.address().port}/carousel_01.html`;

const userDataDir = path.join(DIR, '.chrome_tmp_c1');
fs.mkdirSync(userDataDir, { recursive: true });
const chrome = spawn(CHROME, [
  '--headless=new', `--remote-debugging-port=${DEBUG_PORT}`, `--user-data-dir=${userDataDir}`,
  `--window-size=${W},${H}`, '--hide-scrollbars', '--disable-gpu-sandbox', '--no-first-run', '--no-default-browser-check',
  pageUrl
], { stdio: 'ignore' });

async function getWsUrl() {
  for (let i = 0; i < 40; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${DEBUG_PORT}/json`)).json();
      const target = list.find(t => t.type === 'page' && t.webSocketDebuggerUrl);
      if (target) return target.webSocketDebuggerUrl;
    } catch {}
    await new Promise(r => setTimeout(r, 250));
  }
  throw new Error('Could not connect to Chrome CDP');
}

const ws = new WebSocket(await getWsUrl());
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let idCounter = 0;
const pending = new Map();
ws.onmessage = (ev) => {
  const d = JSON.parse(ev.data);
  if (d.id && pending.has(d.id)) {
    const { resolve, reject } = pending.get(d.id);
    pending.delete(d.id);
    if (d.error) reject(new Error(JSON.stringify(d.error))); else resolve(d.result);
  }
};
const send = (method, params = {}) => new Promise((resolve, reject) => {
  const id = ++idCounter;
  pending.set(id, { resolve, reject });
  ws.send(JSON.stringify({ id, method, params }));
});

await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: pageUrl });
for (let i = 0; i < 60; i++) {
  const r = await send('Runtime.evaluate', { expression: `typeof window.isReady === 'function' && window.isReady()`, returnByValue: true });
  if (r?.result?.value === true) break;
  await new Promise(r => setTimeout(r, 150));
}
await new Promise(r => setTimeout(r, 200));

const shot = await send('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: W, height: H, scale: 1 } });
const panoPath = path.join(DIR, 'preview_panoramico_3_slides.png');
fs.writeFileSync(panoPath, Buffer.from(shot.data, 'base64'));
console.log('Saved panorama:', panoPath);

ws.close(); chrome.kill(); server.close();
try { await new Promise(r => setTimeout(r, 350)); fs.rmSync(userDataDir, { recursive: true, force: true }); } catch {}
