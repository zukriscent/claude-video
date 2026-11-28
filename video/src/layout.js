const { chromium } = require('playwright');
const ctxOpts = { viewport:{width:432,height:728}, deviceScaleFactor:1, isMobile:true, hasTouch:true,
  userAgent:'Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36'};
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext(ctxOpts);
  const out = {};
  // artifact
  let p = await ctx.newPage();
  await p.goto('https://claude.ai/artifact/231pz4fndysRDAnEHBrtJi',{waitUntil:'load',timeout:60000}); await p.waitForTimeout(6000);
  console.log('frames', p.frames().map(f=>f.url().slice(0,80)));
  const tg = p.frameLocator('iframe').first().getByText('Join Group Telegram').first();
  let el; try { el = await p.getByText('Join Group Telegram').first().boundingBox({timeout:3000}); } catch(e) {}
  if (!el) { for (const f of p.frames()) { const l=f.getByText('Join Group Telegram').first(); if (await l.count()) { const h = await l.locator('xpath=ancestor::a[1]').boundingBox(); el=h; break; } } }
  else { el = await p.getByText('Join Group Telegram').first().locator('xpath=ancestor::a[1]').boundingBox(); }
  out.art = { tgBtn: el };
  // tg main
  p = await ctx.newPage(); await p.goto('https://t.me/ZzscentFrag',{waitUntil:'networkidle'}); await p.waitForTimeout(1500);
  out.tgmain = { preview: await p.getByText('Preview channel').first().boundingBox(), view: await p.getByText('View in Telegram',{exact:false}).first().boundingBox() };
  // tg s
  p = await ctx.newPage(); await p.goto('https://t.me/s/ZzscentFrag',{waitUntil:'networkidle'}); await p.waitForTimeout(2500);
  out.tgs = await p.evaluate(() => {
    const se = document.scrollingElement;
    const msgs = [...document.querySelectorAll('.tgme_widget_message_wrap')].map(w => {
      const r = w.getBoundingClientRect(); const t = w.querySelector('.tgme_widget_message_text');
      const tr = t ? t.getBoundingClientRect() : null;
      return { y: r.top + scrollY, h: r.height, text: t ? t.innerText.slice(0,80) : '', ty: tr ? tr.top+scrollY : null, tx: tr?tr.left:null, tw: tr?tr.width:null, th: tr?tr.height:null };
    });
    const j = [...document.querySelectorAll('a')].find(a => /join/i.test(a.innerText));
    const jr = j ? j.getBoundingClientRect() : null;
    const hdr = document.querySelector('header, .tgme_header'); 
    return { scrollY, H: se.scrollHeight, msgs, join: jr && {x:jr.x,y:jr.y,w:jr.width,h:jr.height}, hdrH: hdr ? hdr.getBoundingClientRect().height : null };
  });
  require('fs').writeFileSync('layout.json', JSON.stringify(out,null,1));
  console.log(JSON.stringify(out.art), JSON.stringify(out.tgmain), out.tgs.scrollY, out.tgs.H, JSON.stringify(out.tgs.join), out.tgs.hdrH);
  out.tgs.msgs.forEach((m,i)=>console.log(i, Math.round(m.y), Math.round(m.h), m.ty&&Math.round(m.ty), m.th&&Math.round(m.th), m.text.replace(/\n/g,' | ')));
  await b.close();
})();
