// Capture real page screenshots for the tutorial video.
const { chromium } = require('playwright');
const fs = require('fs');
const ctxOpts = { viewport: { width: 432, height: 728 }, deviceScaleFactor: 2.5, isMobile: true, hasTouch: true,
  userAgent: 'Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36' };
(async () => {
  fs.mkdirSync('shots/tgs', { recursive: true });
  const b = await chromium.launch(); const ctx = await b.newContext(ctxOpts);
  let p = await ctx.newPage();
  await p.goto('https://claude.ai/artifact/231pz4fndysRDAnEHBrtJi', { waitUntil: 'load', timeout: 60000 });
  await p.waitForTimeout(7000);
  await p.screenshot({ path: 'shots/claude.png' });

  p = await ctx.newPage();
  await p.goto('https://t.me/ZzscentFrag', { waitUntil: 'networkidle' }); await p.waitForTimeout(1500);
  await p.screenshot({ path: 'shots/tgmain.png' });

  p = await ctx.newPage();
  await p.goto('https://t.me/s/ZzscentFrag', { waitUntil: 'networkidle' }); await p.waitForTimeout(2000);
  const ys = JSON.parse(fs.readFileSync('scrolls.json'));
  // warm up: pass through the whole range so every photo is loaded
  for (let y = ys[ys.length - 1]; y >= ys[0]; y -= 300) { await p.evaluate(v => scrollTo(0, v), y); await p.waitForTimeout(120); }
  await p.waitForLoadState('networkidle'); await p.waitForTimeout(1500);
  for (const y of ys) {
    await p.evaluate(v => scrollTo(0, v), y);
    await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
    await p.screenshot({ path: `shots/tgs/${y}.jpg`, type: 'jpeg', quality: 93 });
  }
  console.log('captured', ys.length);
  await b.close();
})();
