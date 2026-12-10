// Minimal ASAR reader: list / extract files from an Electron asar archive.
// usage: node asar.mjs list <asar> [filter]
//        node asar.mjs cat  <asar> <internal path>
import { open, readFile } from 'node:fs/promises';

const [cmd, asarPath, arg] = process.argv.slice(2);
const fd = await open(asarPath, 'r');

const head = Buffer.alloc(16);
await fd.read(head, 0, 16, 0);
const headerSize = head.readUInt32LE(4);
const jsonLen = head.readUInt32LE(12);
const jsonBuf = Buffer.alloc(jsonLen);
await fd.read(jsonBuf, 0, jsonLen, 16);
const header = JSON.parse(jsonBuf.toString('utf8'));
const DATA_OFFSET = 16 + headerSize;

function walk(node, prefix = '') {
  const out = [];
  if (node.files) {
    for (const [name, child] of Object.entries(node.files)) {
      const p = prefix ? `${prefix}/${name}` : name;
      if (child.files) out.push({ dir: p }, ...walk(child, p));
      else out.push({ path: p, size: child.size, offset: Number(child.offset), unpacked: !!child.unpacked });
    }
  }
  return out;
}

const all = walk(header);

if (cmd === 'list') {
  const f = arg ? new RegExp(arg) : null;
  for (const e of all) {
    if (e.dir) continue;
    if (f && !f.test(e.path)) continue;
    console.log(`${String(e.size).padStart(9)}  ${e.path}`);
  }
} else if (cmd === 'cat') {
  const e = all.find((x) => x.path === arg);
  if (!e) { console.error('not found'); process.exit(1); }
  const buf = Buffer.alloc(e.size);
  await fd.read(buf, 0, e.size, DATA_OFFSET + e.offset);
  process.stdout.write(buf);
} else {
  console.error('usage: list|cat');
  process.exit(1);
}
await fd.close();
