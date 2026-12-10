// LCEDA 协作观察窗 —— 本地仪表盘服务
// 用法: node server.mjs --session <sessionId> --port 7799
import { createServer } from 'node:http';
import { execFile, spawn } from 'node:child_process';
import { readFile, writeFile, mkdir, stat } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = resolve(fileURLToPath(new URL('.', import.meta.url)));
const EXE = 'C:\\Program Files (x86)\\lceda-pro\\lceda-pro.exe';
const SHOTS = join(HERE, 'shots');
const STATE_FILE = join(HERE, 'state.json');
const CONTROL_FILE = join(HERE, 'control.jsonl');

const argv = process.argv.slice(2);
const arg = (name, def) => {
  const i = argv.indexOf('--' + name);
  return i >= 0 && argv[i + 1] ? argv[i + 1] : def;
};
let SESSION = arg('session', '');
const PORT = Number(arg('port', '7799'));

let state = {
  session: SESSION,
  project: '',
  stage: 'idle',
  stages: [],
  status: 'running', // running | paused | waiting-approval | done | error
  log: [],
  notes: [],
  updated: new Date().toISOString(),
};

const control = []; // {id, action, text, at, consumed}
let captureInFlight = null;
let lastCapture = 0;

await mkdir(SHOTS, { recursive: true });

async function loadState() {
  try { Object.assign(state, JSON.parse(await readFile(STATE_FILE, 'utf8'))); } catch {}
  if (SESSION) state.session = SESSION;
}
async function saveState() {
  state.updated = new Date().toISOString();
  await writeFile(STATE_FILE, JSON.stringify(state, null, 2), 'utf8');
}
await loadState();

function listSessions() {
  return new Promise((resolve) => {
    execFile(EXE, ['session', 'list'], { timeout: 12000, windowsHide: true }, (err, stdout) => {
      if (err) return resolve([]);
      try {
        const line = String(stdout).trim().split('\n').filter(Boolean).pop();
        const j = JSON.parse(line);
        resolve(Array.isArray(j.value) ? j.value : []);
      } catch { resolve([]); }
    });
  });
}

async function resolveSession() {
  const alive = (await listSessions()).filter((s) => s && s.status === 'alive');
  if (state.session && alive.some((s) => s.sessionId === state.session)) return state.session;
  const pick = alive[alive.length - 1];
  if (pick) {
    state.session = pick.sessionId;
    if (!state.project && pick.path) state.project = String(pick.path).split('/').pop() || '';
    return pick.sessionId;
  }
  return '';
}

function runCapture(kind = 'sch') {
  return new Promise((res) => {
    resolveSession().then((session) => {
      if (!session) return res({ ok: false, error: 'no alive LCEDA session' });
      const script = join(HERE, kind === 'pcb' ? 'capture_pcb.js' : 'capture.js');
      const child = spawn(EXE, [
        'invoke', '--session', session,
        '--code-file', script,
        '--ext-uuid', 'eda', '--timeout', '120000',
      ], { windowsHide: true });
      let out = '';
      const timer = setTimeout(() => { try { child.kill(); } catch {} }, 130000);
      child.stdout.on('data', (d) => { out += d.toString(); });
      child.stderr.on('data', (d) => { out += d.toString(); });
      child.on('close', () => {
        clearTimeout(timer);
        let ok = false, obj = null;
        try { obj = JSON.parse(out.trim().split('\n').filter(Boolean).pop()); ok = !!(obj && obj.ok); } catch {}
        res({ ok, raw: out.slice(0, 500), at: new Date().toISOString() });
      });
      child.on('error', (e) => res({ ok: false, error: String(e && e.message) }));
    });
  });
}

const MIME = { '.png': 'image/png', '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8' };

function send(res, code, body, type = 'application/json; charset=utf-8') {
  res.writeHead(code, { 'Content-Type': type, 'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store' });
  res.end(body);
}

async function body(req) {
  const chunks = [];
  for await (const c of req) chunks.push(c);
  const t = Buffer.concat(chunks).toString('utf8');
  try { return t ? JSON.parse(t) : {}; } catch { return {}; }
}

const server = createServer(async (req, res) => {
  const url = new URL(req.url, `http://127.0.0.1:${PORT}`);

  if (req.method === 'OPTIONS') {
    res.writeHead(204, {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'GET,POST,OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
    });
    return res.end();
  }

  try {
    if (url.pathname === '/' || url.pathname === '/index.html') {
      const html = await readFile(join(HERE, 'index.html'), 'utf8');
      return send(res, 200, html, MIME['.html']);
    }

    if (url.pathname === '/state' && req.method === 'GET') {
      return send(res, 200, JSON.stringify(state));
    }

    if (url.pathname === '/state' && req.method === 'POST') {
      const patch = await body(req);
      for (const k of ['project', 'stage', 'status', 'session']) if (patch[k] != null) state[k] = patch[k];
      if (patch.stages) state.stages = patch.stages;
      if (patch.log) state.log.push(...(Array.isArray(patch.log) ? patch.log : [patch.log]));
      if (state.log.length > 400) state.log = state.log.slice(-400);
      state.log = state.log.map((l) => (typeof l === 'string' ? { ts: new Date().toISOString(), msg: l } : l));
      await saveState();
      return send(res, 200, JSON.stringify({ ok: true }));
    }

    if (url.pathname === '/shot.png') {
      const p = join(SHOTS, 'live.png');
      const want = url.searchParams.get('kind') === 'pcb' ? 'pcb' : 'sch';
      if (!captureInFlight) {
        const fresh = existsSync(p) ? (Date.now() - (await stat(p)).mtimeMs) : Infinity;
        if (url.searchParams.get('refresh') === '1' || fresh > 8000) {
          captureInFlight = runCapture(want).finally(() => { captureInFlight = null; lastCapture = Date.now(); });
        }
      }
      if (existsSync(p)) {
        const buf = await readFile(p);
        return send(res, 200, buf, 'image/png');
      }
      return send(res, 404, 'no shot yet', 'text/plain; charset=utf-8');
    }

    if (url.pathname === '/control' && req.method === 'POST') {
      const c = await body(req);
      const item = { id: control.length + 1, action: c.action || 'note', text: c.text || '', at: new Date().toISOString(), consumed: false };
      control.push(item);
      if (c.action === 'pause') state.status = 'paused';
      if (c.action === 'resume' || c.action === 'step') state.status = 'running';
      if (c.action === 'abort') state.status = 'error';
      state.log.push({ ts: item.at, msg: `[人类] ${item.action}${item.text ? ': ' + item.text : ''}` });
      await saveState();
      await writeFile(CONTROL_FILE, control.map((x) => JSON.stringify(x)).join('\n') + '\n', 'utf8');
      return send(res, 200, JSON.stringify({ ok: true, id: item.id }));
    }

    if (url.pathname === '/control' && req.method === 'GET') {
      const since = Number(url.searchParams.get('since') || '0');
      return send(res, 200, JSON.stringify(control.filter((c) => c.id > since)));
    }

    if (url.pathname === '/note' && req.method === 'POST') {
      const n = await body(req);
      const item = { ts: new Date().toISOString(), text: n.text || '', x: n.x ?? null, y: n.y ?? null };
      state.notes.push(item);
      state.log.push({ ts: item.ts, msg: `[批注] ${item.text}${item.x != null ? ` @(${item.x},${item.y})` : ''}` });
      await saveState();
      return send(res, 200, JSON.stringify({ ok: true }));
    }

    if (url.pathname === '/reset' && req.method === 'POST') {
      state.project = '';
      state.stage = 'idle';
      state.stages = [];
      state.status = 'running';
      state.log = [];
      state.notes = [];
      control.length = 0;
      state.session = '';
      try { const { unlink } = await import('node:fs/promises'); await unlink(join(SHOTS, 'live.png')); } catch {}
      await saveState();
      return send(res, 200, JSON.stringify({ ok: true }));
    }

    if (url.pathname === '/capture' && req.method === 'POST') {
      const r = await runCapture(url.searchParams.get('kind') === 'pcb' ? 'pcb' : 'sch');
      return send(res, 200, JSON.stringify(r));
    }

    return send(res, 404, JSON.stringify({ error: 'not found' }));
  } catch (e) {
    return send(res, 500, JSON.stringify({ error: String(e && e.message || e) }));
  }
});

server.listen(PORT, '127.0.0.1', () => {
  console.log(`LCEDA viewer: http://127.0.0.1:${PORT}  session=${state.session || '(none)'}`);
});
