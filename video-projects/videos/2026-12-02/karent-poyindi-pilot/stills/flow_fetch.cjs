// Save every image tile of a Flow project to a folder, via flow-mcp's Chrome (CDP 9333, same Google account).
// usage: node flow_fetch.cjs <projectUrl> <outDir> [prefix]
// Tiles are saved newest first as <prefix>NN.webp, with an index.json of src -> file (so reruns skip known ones).
const { chromium } = require(process.env.HOME + '/flow-mcp/node_modules/playwright-core');
const fs = require('fs'), path = require('path'), crypto = require('crypto');
(async () => {
  const [url, out, prefix = 'flow_'] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const idxPath = path.join(out, 'index.json');
  const idx = fs.existsSync(idxPath) ? JSON.parse(fs.readFileSync(idxPath)) : {};
  const browser = await chromium.connectOverCDP('http://127.0.0.1:9333');
  const ctx = browser.contexts()[0];
  const page = ctx.pages()[0] || (await ctx.newPage());
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('img[alt*="user\'s image"]', { timeout: 60000 });
  // scroll so lazy tiles load
  // the grid is virtualised: collect tiles while scrolling, in first-seen (newest-first) order
  const srcs = []; const seen = new Set();
  await page.mouse.move(800, 400);
  for (let i = 0; i < 60; i++) {
    await page.waitForTimeout(600);
    const now = await page.$$eval('img[alt*="user\'s image"]', (ims) => ims.map((im) => im.src));
    for (const s of now) { const b = s.split('=')[0]; if (!seen.has(b)) { seen.add(b); srcs.push(s); } }
    await page.mouse.wheel(0, 300);
  }
  let n = 0;
  for (const src of srcs) {
    const key = crypto.createHash('sha1').update(src.split('=')[0]).digest('hex').slice(0, 12);
    if (Object.values(idx).some((v) => v.key === key)) continue;
    const r = await page.request.get(src);
    if (!r.ok()) { console.log('FAIL', r.status(), key); continue; }
    const buf = await r.body();
    const h = crypto.createHash('sha1').update(buf).digest('hex').slice(0, 12);
    if (Object.values(idx).some((v) => v.hash === h)) continue;
    const file = `${prefix}${h}.webp`;
    fs.writeFileSync(path.join(out, file), buf);
    idx[file] = { key, hash: h, order: srcs.indexOf(src), saved: new Date().toISOString() };
    n++;
  }
  fs.writeFileSync(idxPath, JSON.stringify(idx, null, 1));
  console.log(`tiles ${srcs.length}, new ${n}`);
  await browser.close().catch(() => {});
})().catch((e) => { console.error(e.message); process.exit(1); });
