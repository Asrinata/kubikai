const { chromium } = require('playwright'); const http = require('http'); const fs = require('fs'); const path = require('path');
const kok = __dirname;
const sv = http.createServer((q, s) => { const f = path.join(kok, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); return s.end(); }
  s.writeHead(200, {'Content-Type': f.endsWith('.js') ? 'text/javascript' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream'}); s.end(d); }); }).listen(8765);
(async () => {
  const b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']});
  const p = await b.newPage(); p.on('pageerror', e => console.log('HATA', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('KONSOL', m.text()); });
  for (const [ad, qs] of JSON.parse(process.argv[2])) {
    await p.goto('http://localhost:8765/index.html?' + qs);
    await p.waitForFunction(() => window.HAZIR, null, {timeout: 180000});
    const v = await p.evaluate(() => window.HAZIR);
    fs.writeFileSync(path.join(kok, ad), Buffer.from(v.split(',')[1], 'base64')); console.log('yazıldı', ad);
  }
  await b.close(); sv.close();
})();
