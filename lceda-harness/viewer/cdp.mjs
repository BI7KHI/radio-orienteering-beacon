// LCEDA CDP bridge: stream the real editor frame + forward input.
// Requires lceda-pro started with --remote-debugging-port=9222.
// usage: node cdp.mjs [--port 7800] [--cdp 9222]
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const opt = (n, d) => { const i = argv.indexOf('--' + n); return i >= 0 ? argv[i + 1] : d; };
const PORT = Number(opt('port', '7800'));
const CDP = Number(opt('cdp', '9222'));

let ws = null, msgId = 0;
const pending = new Map();
let viewport = { w: 1600, h: 900 };
let frame = null;       // Buffer
let frameSeq = 0;
let lastRequest = 0;
let lastFrameAt = 0;
let capturing = false;
let captures = 0;
let targetInfo = null;
let calm = false;

async function listTargets() {
  const r = await fetch(`http://127.0.0.1:${CDP}/json/list`);
  return r.json();
}

function send(method, params = {}) {
  const id = ++msgId;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((res, rej) => {
    pending.set(id, res);
    setTimeout(() => { if (pending.delete(id)) rej(new Error('cdp timeout ' + method)); }, 8000);
  });
}

async function attach(target) {
  const targets = await listTargets();
  const pages = targets.filter((t) => t.type === 'page');
  const withPath = pages.filter((t) => /:\//.test(t.title));
  let page = target;
  if (!page) page = withPath[withPath.length - 1] || pages.find((t) => /鍢夌珛鍒泑EDA/i.test(t.title)) || pages[0];
  if (page && page.webSocketDebuggerUrl === undefined) page = pages.find((t) => t.id === page.id);
  if (!page) throw new Error('no page target');
  if (ws) { try { ws.close(); } catch {} ws = null; }
  targetInfo = { id: page.id, title: page.title };
  frame = null;
  ws = new WebSocket(page.webSocketDebuggerUrl);
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m.result); pending.delete(m.id); return; }
    if (m.method === 'Page.screencastFrame') {
      // Screencast pushes frames only when the page actually paints, so the real
      // window is never forced to re-raster (that is what made it flash).
      const p = m.params || {};
      if (p.data && !calm) { frame = Buffer.from(p.data, 'base64'); frameSeq++; lastFrameAt = Date.now(); }
      if (p.sessionId !== undefined) {
        try { ws.send(JSON.stringify({ id: ++msgId, method: 'Page.screencastFrameAck', params: { sessionId: p.sessionId } })); } catch {}
      }
    }
  });
  await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
  await send('Page.enable');
  await refreshViewport();
  try {
    await send('Page.startScreencast', { format: 'jpeg', quality: 45, maxWidth: 1400, maxHeight: 900, everyNthFrame: 3 });
  } catch {}
}

async function refreshViewport() {
  const m = await send('Page.getLayoutMetrics');
  const vp = m.cssVisualViewport || m.visualViewport;
  viewport = { w: Math.round(vp.clientWidth), h: Math.round(vp.clientHeight) };
}

async function capture() {
  if (capturing || !ws || calm) return;
  capturing = true;
  try {
    // Safety net only: the screencast is the primary source. Full-surface, scale 1
    // (a fractional clip scale forces a re-raster and makes the real window flash).
    const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 55, fromSurface: false });
    if (r && r.data) { frame = Buffer.from(r.data, 'base64'); frameSeq++; lastFrameAt = Date.now(); captures++; }
  } catch {}
  capturing = false;
}

// Only fill gaps (startup, idle pages) 鈥?never drive the window's paint loop.
setInterval(() => {
  if (Date.now() - lastRequest < 4000 && Date.now() - lastFrameAt > 8000) capture();
}, 700);

const server = createServer(async (req, res) => {
  const url = new URL(req.url, `http://127.0.0.1:${PORT}`);
  const cors = { 'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store' };
  if (req.method === 'OPTIONS') {
    res.writeHead(204, { ...cors, 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type' });
    return res.end();
  }

  if (url.pathname === '/dismiss' && req.method === 'POST') {
    try {
      const expr = "(()=>{const hit=[...document.querySelectorAll('*')].some(e=>e.children.length===0&&((e.innerText||'').includes('瀛樺湪鏂扮増鏈?)||(e.innerText||'').includes('鏄惁绔嬪嵆涓嬭浇')));if(!hit)return 'none';const bs=[...document.querySelectorAll('button')].filter(b=>(b.innerText||'').trim()==='鍙栨秷');if(!bs.length)return 'no-button';bs[bs.length-1].click();return 'clicked'})()";
      const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true });
      res.writeHead(200, { 'Content-Type': 'application/json', ...cors });
      return res.end(JSON.stringify({ ok: true, result: r && r.result && r.result.value }));
    } catch (e) {
      res.writeHead(500, { 'Content-Type': 'application/json', ...cors });
      return res.end(JSON.stringify({ ok: false, error: String(e && e.message) }));
    }
  }

  if (url.pathname === '/calm') {
    calm = url.searchParams.get('on') === '1';
    res.writeHead(200, { 'Content-Type': 'application/json', ...cors });
    return res.end(JSON.stringify({ ok: true, calm }));
  }

  if (url.pathname === '/targets') {
    const list = await listTargets();
    res.writeHead(200, { 'Content-Type': 'application/json', ...cors });
    return res.end(JSON.stringify({
      current: targetInfo,
      pages: list.filter((t) => t.type === 'page').map((t) => ({ id: t.id, title: t.title })),
    }));
  }

  if (url.pathname === '/select' && req.method === 'POST') {
    const chunks = [];
    for await (const c of req) chunks.push(c);
    let body = {};
    try { body = JSON.parse(Buffer.concat(chunks).toString('utf8')); } catch {}
    const list = await listTargets();
    const pages = list.filter((t) => t.type === 'page');
    let page;
    if (body.id) page = pages.find((t) => t.id === body.id);
    else if (body.match) page = pages.filter((t) => t.title.includes(body.match)).pop();
    else page = null;
    if (!page) {
      res.writeHead(404, { 'Content-Type': 'application/json', ...cors });
      return res.end(JSON.stringify({ ok: false, error: 'target not found', pages: pages.map((t) => t.title) }));
    }
    try { await attach(page); } catch (e) {
      res.writeHead(500, { 'Content-Type': 'application/json', ...cors });
      return res.end(JSON.stringify({ ok: false, error: String(e && e.message) }));
    }
    res.writeHead(200, { 'Content-Type': 'application/json', ...cors });
    return res.end(JSON.stringify({ ok: true, current: targetInfo }));
  }

  if (url.pathname === '/native') {
    const html = await readFile(join(HERE, 'native.html'), 'utf8');
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    return res.end(html);
  }

  if (url.pathname === '/status') {
    res.writeHead(200, { 'Content-Type': 'application/json', ...cors });
    return res.end(JSON.stringify({ ok: !!ws, target: targetInfo, viewport, seq: frameSeq, captures, cdp: CDP, calm }));
  }

  if (url.pathname === '/frame') {
    lastRequest = Date.now();
    if (!frame) { await capture(); await refreshViewport().catch(() => {}); }
    if (!frame) { res.writeHead(503, cors); return res.end('no frame'); }
    res.writeHead(200, {
      'Content-Type': 'image/jpeg', ...cors,
      'X-Width': String(viewport.w), 'X-Height': String(viewport.h), 'X-Seq': String(frameSeq),
    });
    return res.end(frame);
  }

  if (url.pathname === '/input' && req.method === 'POST') {
    const chunks = [];
    for await (const c of req) chunks.push(c);
    let body = {};
    try { body = JSON.parse(Buffer.concat(chunks).toString('utf8')); } catch {}
    const events = Array.isArray(body.events) ? body.events : [body];
    try {
      for (const e of events) await dispatch(e);
    } catch (err) { /* keep the stream alive */ }
    res.writeHead(200, { 'Content-Type': 'application/json', ...cors });
    return res.end(JSON.stringify({ ok: true }));
  }

  res.writeHead(404, cors);
  res.end('not found');
});

async function dispatch(e) {
  if (!ws) return;
  if (e.t === 'm') {
    const type = e.type === 'down' ? 'mousePressed' : e.type === 'up' ? 'mouseReleased' : 'mouseMoved';
    const button = e.button || (e.type === 'move' ? 'none' : 'left');
    // Chromium needs the pressed-button bitmask to match `button`; right is 2,
    // middle is 4. Sending 1 for every press made right-click a no-op.
    const mask = button === 'right' ? 2 : button === 'middle' ? 4 : button === 'left' ? 1 : 0;
    await send('Input.dispatchMouseEvent', {
      type, x: e.x * viewport.w, y: e.y * viewport.h,
      button,
      buttons: type === 'mousePressed' ? mask : 0,
      clickCount: type === 'mouseMoved' ? 0 : 1,
    });
  } else if (e.t === 'w') {
    await send('Input.dispatchMouseEvent', {
      type: 'mouseWheel', x: e.x * viewport.w, y: e.y * viewport.h, deltaX: 0, deltaY: e.dy || 0,
    });
  } else if (e.t === 'k') {
    const key = e.key || '';
    const base = { key, code: e.code || '', windowsVirtualKeyCode: e.vk || 0, nativeVirtualKeyCode: e.vk || 0, modifiers: e.modifiers || 0 };
    if (e.type === 'char' && e.text) await send('Input.insertText', { text: e.text });
    else await send('Input.dispatchKeyEvent', { type: e.type === 'down' ? 'rawKeyDown' : 'keyUp', ...base, text: e.type === 'down' ? (e.text || '') : '' });
  }
}

server.listen(PORT, '127.0.0.1', async () => {
  console.log(`LSEDA CDP bridge: http://127.0.0.1:${PORT}/native  (cdp ${CDP})`);
  try { await attach(); console.log('attached:', targetInfo); }
  catch (e) { console.error('attach failed:', e.message); }
});
