// gl3d bridge: Python ⇄ (stdin/stdout) ⇄ this Node process ⇄ headless Chromium (three.js, SwiftShader WebGL2).
// Requests: one JSON per line {id, op: 'scene'|'dyn'|'frame'|'quit', arg}. Replies: 4-byte LE length + payload
// (frame → raw bytes; other ops → UTF-8 JSON).
const path = require('path');
const fs = require('fs');
const readline = require('readline');
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require(path.join(require('child_process').execSync('npm root -g').toString().trim(), 'playwright'))); }

const DIR = __dirname;
const FILES = {
  'three.module.min.js': path.join(DIR, 'node_modules/three/build/three.module.min.js'),
  'page.js': path.join(DIR, 'page.js'),
};

function send(buf) {
  const h = Buffer.alloc(4); h.writeUInt32LE(buf.length, 0);
  process.stdout.write(h); process.stdout.write(buf);
}

(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage();
  page.on('console', m => process.stderr.write('[page] ' + m.text() + '\n'));
  page.on('pageerror', e => process.stderr.write('[page error] ' + e.message + '\n'));
  await page.route('http://gl.local/**', r => {
    const name = r.request().url().split('/').pop();
    if (name === '' || name === 'index.html')
      return r.fulfill({ contentType: 'text/html', body: '<!doctype html><html><body style="margin:0"><canvas id="c"></canvas><script type="module" src="page.js"></script></body></html>' });
    const f = FILES[name];
    if (!f) return r.fulfill({ status: 404, body: '' });
    return r.fulfill({ contentType: 'application/javascript', body: fs.readFileSync(f) });
  });
  await page.goto('http://gl.local/index.html');
  await page.waitForFunction(() => window.GL_READY === true);
  send(Buffer.from(JSON.stringify({ ready: true })));

  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity, terminal: false });
  for await (const line of rl) {
    if (!line.trim()) continue;
    const req = JSON.parse(line);
    try {
      if (req.op === 'quit') { send(Buffer.from('{}')); break; }
      if (req.op === 'frame') {
        const b64 = await page.evaluate(a => window.GL.frame(a), req.arg);
        send(Buffer.from(b64, 'base64'));
      } else {
        const r = await page.evaluate(([op, a]) => window.GL[op](a), [req.op, req.arg]);
        send(Buffer.from(JSON.stringify({ ok: r })));
      }
    } catch (e) {
      process.stderr.write('[gl3d] ' + e.stack + '\n');
      send(Buffer.from(JSON.stringify({ error: String(e) })));
    }
  }
  await browser.close();
  process.exit(0);
})();
