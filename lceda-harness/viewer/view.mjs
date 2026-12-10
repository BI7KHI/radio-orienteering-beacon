// Agent helper for the LCEDA viewer bridge.
//   node view.mjs push   --project X --stage layout/place --status running --log "placing R1" [--stages "open:done,place:active"]
//   node view.mjs poll   [--since 0]          -> prints pending human controls (JSON)
//   node view.mjs wait   [--until approve]    -> blocks until a matching control arrives
//   node view.mjs note   --text "..."          -> append a note as the agent
//   node view.mjs reset
const BASE = process.env.LCEDA_VIEW_URL || 'http://127.0.0.1:7799';
const argv = process.argv.slice(2);
const cmd = argv[0];
const arg = (name, def) => {
  const i = argv.indexOf('--' + name);
  return i >= 0 && argv[i + 1] !== undefined ? argv[i + 1] : def;
};

async function post(path, body) {
  const r = await fetch(BASE + path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
  return r.json();
}

async function get(path) {
  const r = await fetch(BASE + path);
  return r.json();
}

const stagesArg = arg('stages');
const stages = stagesArg
  ? stagesArg.split(',').map((s) => { const [name, status] = s.split(':'); return { name, status: status || '' }; })
  : undefined;

if (cmd === 'push') {
  const body = {
    project: arg('project'),
    stage: arg('stage'),
    status: arg('status'),
    stages,
    log: arg('log') ? [arg('log')] : undefined,
  };
  console.log(JSON.stringify(await post('/state', body)));
} else if (cmd === 'poll') {
  const since = Number(arg('since', '0'));
  console.log(JSON.stringify(await get(`/control?since=${since}`)));
} else if (cmd === 'wait') {
  const until = arg('until', '');
  const deadline = Date.now() + Number(arg('timeout', '600000'));
  let since = Number(arg('since', '0'));
  while (Date.now() < deadline) {
    const items = await get(`/control?since=${since}`);
    for (const it of items) {
      since = Math.max(since, it.id);
      if (!until || it.action === until || it.action === 'abort') {
        console.log(JSON.stringify(it));
        process.exit(0);
      }
    }
    await new Promise((r) => setTimeout(r, 1500));
  }
  console.error('timeout');
  process.exit(2);
} else if (cmd === 'note') {
  console.log(JSON.stringify(await post('/note', { text: arg('text', '') })));
} else if (cmd === 'reset') {
  console.log(JSON.stringify(await post('/reset', {})));
} else {
  console.error('usage: push|poll|wait|note|reset');
  process.exit(1);
}
