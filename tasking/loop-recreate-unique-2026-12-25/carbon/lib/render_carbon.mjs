#!/usr/bin/env node
/**
 * carbon/lib/render_carbon.mjs — Deterministic 1080x1920 60fps Three.js CDN WebGL Renderer
 *
 * - Loads Three.js v0.170.0 strictly from shared jsDelivr CDN (NEVER inline).
 * - Injects pre-computed deterministic rigid-body simulation data (`simData`) into `window.initCarbonScene(simData, config)`.
 * - Captures frame-exact 1080x1920 @ 60fps + virtual wrap frame `F_{N+1}` to prove `F_{N+1} == F_1`!
 */

import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const CARBON_ROOT = path.resolve(HERE, '..');
const W = 1080;
const H = 1920;

function parseArgs(argv) {
  const out = {};
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const k = a.slice(2);
      const v = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : 'true';
      out[k] = v;
    }
  }
  return out;
}

function findChromeBinary() {
  if (process.env.CHROME_PATH && fs.existsSync(process.env.CHROME_PATH)) return process.env.CHROME_PATH;
  const fixed = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
    '/snap/bin/chromium',
  ];
  for (const p of fixed) if (fs.existsSync(p)) return p;
  for (const cmd of ['google-chrome', 'chromium', 'chromium-browser']) {
    const r = spawnSync('which', [cmd], { encoding: 'utf8' });
    if (r.status === 0 && r.stdout.trim()) return r.stdout.trim();
  }
  throw new Error('Chrome/Chromium binary not found. Set CHROME_PATH.');
}

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
};

function startStaticServer(rootDir, simCachePath) {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      const urlPath = decodeURIComponent((req.url || '/').split('?')[0]);
      if (urlPath === '/__sim_data__.json') {
        fs.readFile(simCachePath, (err, data) => {
          if (err) { res.writeHead(404); res.end('No sim data'); return; }
          res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
          res.end(data);
        });
        return;
      }
      const fullPath = path.join(rootDir, urlPath === '/' ? 'index.html' : urlPath);
      if (!fullPath.startsWith(rootDir)) {
        res.writeHead(403);
        res.end('Forbidden');
        return;
      }
      fs.readFile(fullPath, (err, data) => {
        if (err) { res.writeHead(404); res.end('Not found'); return; }
        const ext = path.extname(fullPath).toLowerCase();
        res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
        res.end(data);
      });
    });
    server.on('error', reject);
    server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port }));
  });
}

async function launchChrome(chromeBin, debugPort) {
  const userData = fs.mkdtempSync(path.join(os.tmpdir(), 'carbon-cdp-'));
  const args = [
    '--headless=new',
    '--no-sandbox',
    '--disable-gpu-sandbox',
    '--disable-dev-shm-usage',
    '--mute-audio',
    '--hide-scrollbars',
    '--force-device-scale-factor=1',
    `--window-size=${W},${H}`,
    `--remote-debugging-port=${debugPort}`,
    `--user-data-dir=${userData}`,
    '--use-gl=angle',
    process.platform === 'darwin' ? '--use-angle=metal' : '--use-angle=swiftshader',
    '--enable-webgl',
    '--enable-unsafe-swiftshader',
    '--ignore-gpu-blocklist',
    'about:blank',
  ];
  const proc = spawn(chromeBin, args, { stdio: ['ignore', 'ignore', 'pipe'] });
  let stderr = '';
  proc.stderr.on('data', (d) => { stderr += d.toString(); });

  const deadline = Date.now() + 20000;
  let wsUrl = null;
  while (Date.now() < deadline) {
    try {
      const r = await fetch(`http://127.0.0.1:${debugPort}/json/list`);
      const list = await r.json();
      const page = list.find((t) => t.type === 'page');
      if (page && page.webSocketDebuggerUrl) {
        wsUrl = page.webSocketDebuggerUrl;
        break;
      }
    } catch { /* retry */ }
    await new Promise((r) => setTimeout(r, 120));
  }
  if (!wsUrl) {
    proc.kill('SIGKILL');
    throw new Error(`Failed to connect to Chrome CDP: ${stderr.slice(-400)}`);
  }
  return { proc, wsUrl, userData };
}

class CDPClient {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 0;
    this.pending = new Map();
    this.events = new Map();
  }
  async connect() {
    await new Promise((resolve, reject) => {
      this.ws.addEventListener('open', resolve, { once: true });
      this.ws.addEventListener('error', reject, { once: true });
    });
    this.ws.addEventListener('message', (ev) => {
      const msg = JSON.parse(typeof ev.data === 'string' ? ev.data : ev.data.toString());
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(JSON.stringify(msg.error)));
        else resolve(msg.result);
      } else if (msg.method && this.events.has(msg.method)) {
        for (const fn of this.events.get(msg.method)) fn(msg.params);
      }
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  waitFor(event, timeoutMs = 25000) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Timeout waiting for ${event}`)), timeoutMs);
      const list = this.events.get(event) || [];
      const handler = (p) => {
        clearTimeout(timer);
        this.events.set(event, (this.events.get(event) || []).filter((f) => f !== handler));
        resolve(p);
      };
      list.push(handler);
      this.events.set(event, list);
    });
  }
  close() {
    try { this.ws.close(); } catch { /* ignore */ }
  }
}

async function main() {
  const args = parseArgs(process.argv);
  const sceneRel = args.scene; // relative to carbon/ e.g. styles/s08_scene.html
  const simJsonPath = path.resolve(args['sim-json']);
  const outDir = path.resolve(args['out-dir']);
  const audioWav = path.resolve(args.audio);
  const totalFrames = parseInt(args.frames || '780', 10);
  const fps = parseInt(args.fps || '60', 10);
  const crf = parseInt(args.crf || '19', 10);
  const maxrate = args.maxrate || '4800k';
  const cfg = JSON.parse(args.config || '{}');
  const thumbFrame = parseInt(args['thumb-frame'] || String(Math.round(totalFrames * 0.55)), 10);

  fs.mkdirSync(outDir, { recursive: true });
  const masterMp4 = path.join(outDir, 'master.mp4');
  const thumbPng = path.join(outDir, 'thumbnail.png');

  const chromeBin = findChromeBinary();
  const { server, port } = await startStaticServer(CARBON_ROOT, simJsonPath);
  const debugPort = 9322 + Math.floor(Math.random() * 900);
  const { proc: chromeProc, wsUrl, userData } = await launchChrome(chromeBin, debugPort);
  const cdp = new CDPClient(wsUrl);

  const t0 = Date.now();
  try {
    await cdp.connect();
    await cdp.send('Page.enable');
    await cdp.send('Runtime.enable');
    await cdp.send('Log.enable');
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: W,
      height: H,
      deviceScaleFactor: 1,
      mobile: false,
    });

    const consoleErrors = [];
    cdp.events.set('Runtime.exceptionThrown', [(p) => consoleErrors.push(JSON.stringify(p))]);
    cdp.events.set('Log.entryAdded', [(p) => { if (p?.entry?.level === 'error') consoleErrors.push(p.entry.text + ' ' + (p.entry.url || '')); }]);

    const url = `http://127.0.0.1:${port}/${sceneRel}`;
    let initRes = null;
    for (let attempt = 1; attempt <= 2; attempt++) {
      const loaded = cdp.waitFor('Page.loadEventFired', 30000);
      await cdp.send('Page.navigate', { url });
      await loaded;

      initRes = await cdp.send('Runtime.evaluate', {
        expression: `(async () => {
          const deadline = Date.now() + 20000;
          while (typeof window.initCarbonScene !== 'function' && Date.now() < deadline) {
            await new Promise(r => setTimeout(r, 80));
          }
          if (typeof window.initCarbonScene !== 'function') throw new Error('window.initCarbonScene missing');
          const simResp = await fetch('/__sim_data__.json');
          const simData = await simResp.json();
          const info = await window.initCarbonScene(simData, ${JSON.stringify(cfg)});
          if (typeof window.renderFrame !== 'function') throw new Error('window.renderFrame missing');
          return info || { ok: true };
        })()`,
        awaitPromise: true,
        returnByValue: true,
      });
      if (!initRes.exceptionDetails) break;
      if (attempt === 1) consoleErrors.length = 0;
    }
    if (initRes.exceptionDetails) {
      throw new Error(`Scene init failed: ${JSON.stringify(initRes.exceptionDetails)} | errors=${consoleErrors.join('; ')}`);
    }

    const ff = spawn('ffmpeg', [
      '-y', '-v', 'error',
      '-f', 'image2pipe',
      '-vcodec', 'mjpeg',
      '-r', String(fps),
      '-i', 'pipe:0',
      '-i', audioWav,
      '-map', '0:v:0', '-map', '1:a:0',
      '-c:v', 'libx264',
      '-preset', 'medium',
      '-crf', String(crf),
      '-maxrate', maxrate,
      '-bufsize', '9600k',
      '-pix_fmt', 'yuv420p',
      '-af', 'alimiter=limit=0.72:level=false:asc=true',
      '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
      '-frames:v', String(totalFrames),
      '-movflags', '+faststart',
      masterMp4,
    ], { stdio: ['pipe', 'ignore', 'pipe'] });

    let ffErr = '';
    ff.stderr.on('data', (d) => { ffErr += d.toString(); });
    const ffDone = new Promise((resolve, reject) => {
      ff.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`ffmpeg exited ${code}: ${ffErr}`))));
    });

    for (let fn = 1; fn <= totalFrames; fn++) {
      const r = await cdp.send('Runtime.evaluate', {
        expression: `window.renderFrame(${fn}, ${totalFrames}); true;`,
        returnByValue: true,
      });
      if (r.exceptionDetails) {
        throw new Error(`renderFrame(${fn}) failed: ${JSON.stringify(r.exceptionDetails)}`);
      }
      const shot = await cdp.send('Page.captureScreenshot', {
        format: 'jpeg',
        quality: 96,
        fromSurface: true,
      });
      const buf = Buffer.from(shot.data, 'base64');
      if (!ff.stdin.write(buf)) {
        await new Promise((resolve) => ff.stdin.once('drain', resolve));
      }
      if (fn === thumbFrame) {
        const pngShot = await cdp.send('Page.captureScreenshot', { format: 'png', fromSurface: true });
        fs.writeFileSync(thumbPng, Buffer.from(pngShot.data, 'base64'));
      }
    }

    ff.stdin.end();
    await ffDone;

    // Capture virtual wrap frame F_{N+1} to prove frame-exact F_{N+1} == F_1!
    await cdp.send('Runtime.evaluate', {
      expression: `window.renderFrame(${totalFrames + 1}, ${totalFrames}); true;`,
      returnByValue: true,
    });
    const wrapShot = await cdp.send('Page.captureScreenshot', { format: 'png', fromSurface: true });
    fs.writeFileSync(path.join(outDir, '_wrap_check.png'), Buffer.from(wrapShot.data, 'base64'));

    const elapsed = (Date.now() - t0) / 1000.0;
    console.log(JSON.stringify({ ok: true, scene: sceneRel, frames: totalFrames, elapsed_s: Number(elapsed.toFixed(2)) }));
  } finally {
    cdp.close();
    try { chromeProc.kill('SIGKILL'); } catch { /* ignore */ }
    server.close();
    try { fs.rmSync(userData, { recursive: true, force: true }); } catch { /* ignore */ }
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
