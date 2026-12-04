import { spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';

const PROJECT_DIR = String.raw`C:\Users\PICHAU\.gemini\antigravity\scratch\motion-video-library\brands\atelie-brincante\teaser_2027`;
const CHROME = String.raw`C:\Program Files\Google\Chrome\Application\chrome.exe`;
const FFMPEG = String.raw`C:\Users\PICHAU\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe`;
const AUDIO_M4A = path.join(PROJECT_DIR, 'audio', 'teaser_master_audio.m4a');
const OUT_MP4 = path.join(PROJECT_DIR, 'Atelie_Brincante_Teaser_2027_40s.mp4');
const QA_DIR = path.join(PROJECT_DIR, 'qa_frames');
fs.mkdirSync(QA_DIR, { recursive: true });

const WIDTH = 720;
const HEIGHT = 1280;
const FPS = 30;
const DURATION = 40;
const TOTAL_FRAMES = FPS * DURATION;
const DEBUG_PORT = 9337;

// 1. Minimal static HTTP server for local assets
const mime = { '.html': 'text/html; charset=utf-8', '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml' };
const server = http.createServer((req, res) => {
  const urlPath = decodeURIComponent((req.url || '/').split('?')[0]);
  const fpath = path.join(PROJECT_DIR, urlPath === '/' ? 'teaser_scene.html' : urlPath);
  if (!fs.existsSync(fpath)) { res.writeHead(404); res.end('Not found'); return; }
  const ext = path.extname(fpath).toLowerCase();
  res.writeHead(200, { 'Content-Type': mime[ext] || 'application/octet-stream' });
  fs.createReadStream(fpath).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const httpPort = server.address().port;
const pageUrl = `http://127.0.0.1:${httpPort}/teaser_scene.html`;

// 2. Launch headless Chrome with CDP
const userDataDir = path.join(PROJECT_DIR, '.chrome_tmp');
fs.mkdirSync(userDataDir, { recursive: true });
const chrome = spawn(CHROME, [
  '--headless=new',
  `--remote-debugging-port=${DEBUG_PORT}`,
  `--user-data-dir=${userDataDir}`,
  `--window-size=${WIDTH},${HEIGHT}`,
  '--hide-scrollbars',
  '--disable-gpu-sandbox',
  '--no-first-run',
  '--no-default-browser-check',
  pageUrl
], { stdio: 'ignore' });

async function getWsUrl() {
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${DEBUG_PORT}/json`);
      const list = await r.json();
      const target = list.find(t => t.type === 'page' && t.webSocketDebuggerUrl);
      if (target) return target.webSocketDebuggerUrl;
    } catch {}
    await new Promise(r => setTimeout(r, 250));
  }
  throw new Error('Could not connect to Chrome CDP');
}

const wsUrl = await getWsUrl();
const ws = new WebSocket(wsUrl);
await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });

let msgId = 0;
const pending = new Map();
ws.onmessage = (ev) => {
  const d = JSON.parse(ev.data);
  if (d.id && pending.has(d.id)) {
    const { resolve, reject } = pending.get(d.id);
    pending.delete(d.id);
    if (d.error) reject(new Error(JSON.stringify(d.error)));
    else resolve(d.result);
  }
};
const send = (method, params = {}) => new Promise((resolve, reject) => {
  const id = ++msgId;
  pending.set(id, { resolve, reject });
  ws.send(JSON.stringify({ id, method, params }));
});

await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', {
  width: WIDTH, height: HEIGHT, deviceScaleFactor: 1, mobile: false
});
await send('Page.navigate', { url: pageUrl });
// Wait for all images to decode
for (let i = 0; i < 40; i++) {
  const res = await send('Runtime.evaluate', {
    expression: `Array.from(document.images).every(img => img.complete && img.naturalWidth > 0) && typeof window.renderFrame === 'function'`,
    returnByValue: true
  });
  if (res?.result?.value === true) break;
  await new Promise(r => setTimeout(r, 150));
}

// 3. Pipe deterministic JPEG frames straight into FFmpeg + master audio
const ffArgs = [
  '-y', '-v', 'error',
  '-f', 'image2pipe', '-vcodec', 'mjpeg', '-framerate', String(FPS), '-i', 'pipe:0',
  '-i', AUDIO_M4A,
  '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
  '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
  OUT_MP4
];
const ff = spawn(FFMPEG, ffArgs, { stdio: ['pipe', 'inherit', 'inherit'] });

const qaTimes = new Set([90, 150, 360, 420, 660, 795, 822, 870, 1050]);
const tStart = Date.now();

for (let f = 0; f < TOTAL_FRAMES; f++) {
  const t = f / FPS;
  await send('Runtime.evaluate', { expression: `window.renderFrame(${t.toFixed(5)})` });
  const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 92 });
  const buf = Buffer.from(shot.data, 'base64');
  if (qaTimes.has(f)) {
    fs.writeFileSync(path.join(QA_DIR, `frame_${String(f).padStart(4, '0')}_${t.toFixed(1)}s.jpg`), buf);
  }
  if (!ff.stdin.write(buf)) {
    await new Promise(r => ff.stdin.once('drain', r));
  }
  if (f % 150 === 0 || f === TOTAL_FRAMES - 1) {
    const elapsed = ((Date.now() - tStart) / 1000).toFixed(1);
    console.log(`Rendered frame ${f + 1}/${TOTAL_FRAMES} (t=${t.toFixed(2)}s) in ${elapsed}s`);
  }
}

ff.stdin.end();
await new Promise((resolve, reject) => ff.on('close', c => c === 0 ? resolve() : reject(new Error(`ffmpeg exited ${c}`))));

ws.close();
chrome.kill();
server.close();
fs.rmSync(userDataDir, { recursive: true, force: true });
console.log('DONE! Video saved to:', OUT_MP4);
