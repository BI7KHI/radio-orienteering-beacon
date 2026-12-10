// Host side: keep the LCEDA viewer server alive while DSH runs.
// The server is a plain Node script; it is spawned once and reused.
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));

const CANDIDATES = [
  join(HERE, 'viewer', 'server.mjs'),
  resolve(HERE, '..', 'viewer', 'server.mjs'),
  'C:/Users/Admin/Desktop/radio-orienteering-beacon/lceda-harness/viewer/server.mjs',
];

function resolveServer(config) {
  if (config && typeof config.viewerServer === 'string' && existsSync(config.viewerServer)) return config.viewerServer;
  for (const p of CANDIDATES) if (existsSync(p)) return p;
  return null;
}

async function healthy(port) {
  try {
    const ac = new AbortController();
    const t = setTimeout(() => ac.abort(), 800);
    const r = await fetch(`http://127.0.0.1:${port}/state`, { signal: ac.signal });
    clearTimeout(t);
    return r.ok;
  } catch {
    return false;
  }
}

export function apply(ctx, config = {}) {
  const port = Number(config.port ?? 7799);
  const server = resolveServer(config);
  let child = null;
  let stopped = false;

  if (!server) {
    console.warn('[lceda-view] viewer/server.mjs not found; sidebar panel will show a hint.');
    return;
  }

  const start = async () => {
    if (child || stopped) return;
    if (await healthy(port)) return;
    const args = [server, '--port', String(port)];
    const options = { windowsHide: true, stdio: 'ignore', detached: false };
    try {
      child = spawn(process.execPath, args, { ...options, env: { ...process.env, ELECTRON_RUN_AS_NODE: '1' } });
    } catch {
      child = spawn('node', args, options);
    }
    child.on('error', (e) => {
      console.warn('[lceda-view] failed to start viewer:', e && e.message);
      child = null;
    });
    child.on('exit', () => { child = null; });
  };

  ctx.effect(() => {
    start();
    return () => {
      stopped = true;
      if (child) {
        try { child.kill(); } catch {}
        child = null;
      }
    };
  }, 'lceda-view: viewer server');

  ctx.effect(() => {
    // retry once if the first spawn lost a race with another instance
    const t = setTimeout(() => { healthy(port).then((ok) => { if (!ok) { stopped = false; start(); } }); }, 4000);
    return () => clearTimeout(t);
  }, 'lceda-view: viewer retry');
}
