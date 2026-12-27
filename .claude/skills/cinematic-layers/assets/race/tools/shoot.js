// Headless screenshots and video of the demo (software GL; slow but exact).
//   node tools/shoot.js shots <outdir>          a few stills of chosen states
//   node tools/shoot.js video <outdir> [fps]    frames of the whole show (make the mp4 with ffmpeg)
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const root = path.join(__dirname, '..');
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const file = path.join(root, path.normalize(decodeURIComponent(req.url.split('?')[0])).replace(/^(\.\.[/\\])+/, ''));
  const target = file.endsWith(path.sep) ? file + 'index.html' : file;
  if (!target.startsWith(root) || !fs.existsSync(target)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': types[path.extname(target)] || 'application/octet-stream' });
  fs.createReadStream(target).pipe(res);
});

(async () => {
  const [mode, out, fpsArg] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const open = async query => {
    const page = await browser.newPage({ viewport: mode === 'video' ? { width: 432, height: 768 } : { width: 540, height: 960 } });
    page.on('pageerror', e => console.log('PAGE ERROR', e.message));
    page.on('console', m => { if (/error|warn/i.test(m.type())) console.log(m.type(), m.text().slice(0, 300)); });
    page.setDefaultTimeout(600000);
    await page.goto(`http://127.0.0.1:${server.address().port}/index.html?capture${query}`);
    await page.waitForFunction(() => window.__ready);
    return page;
  };
  const drive = (page, seconds) => page.evaluate(s => { for (let t = 0; t < s; t += 1 / 30) window.__step(1 / 30, false); }, seconds);
  if (mode === 'shots') {
    for (const [name, query, secs] of [['before', '&layers=0', 3], ['dry', '&layers=10', 3], ['rain', '&layers=10&rain', 5]]) {
      const page = await open(query);
      await drive(page, secs);
      const t = Date.now();
      await page.evaluate(() => window.__step(1 / 30));
      await page.screenshot({ path: `${out}/${name}.png` });
      console.log(name, 'frame ms', Date.now() - t, JSON.stringify(await page.evaluate(() => window.__stats())));
      await page.close();
    }
  } else {
    const fps = +(fpsArg || 20);
    const page = await open('&demo');
    const frames = Math.round(33 * fps);
    for (let i = 0; i < frames; i++) {
      await page.evaluate(dt => window.__step(dt), 1 / fps);
      await page.screenshot({ path: `${out}/f${String(i).padStart(5, '0')}.jpg`, quality: 90 });
      if (i % 50 === 0) console.log('frame', i, '/', frames);
    }
  }
  await browser.close();
  server.close();
})();
