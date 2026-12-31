import { createRequire } from 'module';
const require = createRequire('D:/自己项目/henu-cli-河大校园/henu-cli/node_modules/');
const { chromium } = require('playwright-core');
import fs from 'fs';

const query = process.argv[2] || '河南大学 明伦校区 南大门';
const browser = await chromium.launch({
  executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: true,
  args: ['--disable-gpu-sandbox'],
});
const ctx = await browser.newContext({
  locale: 'zh-CN', viewport: { width: 1500, height: 1000 },
  userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
});
const page = await ctx.newPage();
await page.goto('https://cn.bing.com/images/search?q=' + encodeURIComponent(query) + '&form=HDRSC2&qft=+filterui:imagesize-large&first=1', { waitUntil: 'domcontentloaded', timeout: 30000 });
await page.waitForTimeout(2500);
for (let i = 0; i < 3; i++) { await page.mouse.wheel(0, 1800); await page.waitForTimeout(1200); }
const list = await page.evaluate(() => {
  const out = [];
  document.querySelectorAll('a.iusc').forEach(a => {
    try {
      const m = JSON.parse(a.getAttribute('m'));
      out.push({ murl: m.murl, turl: m.turl, title: m.t || '', page: m.purl || '' });
    } catch {}
  });
  return out;
});
console.log('found', list.length);
fs.mkdirSync('photos', { recursive: true });
fs.writeFileSync('photos3/list.json', JSON.stringify(list, null, 1));
const seen = new Set();
let n = 0;
for (const it of list) {
  if (n >= 14) break;
  if (!it.murl || seen.has(it.murl)) continue;
  seen.add(it.murl);
  try {
    const res = await fetch(it.murl, { headers: { 'User-Agent': 'Mozilla/5.0', Referer: it.page || 'https://cn.bing.com/' }, signal: AbortSignal.timeout(15000) });
    if (!res.ok) { console.log('skip', res.status, it.murl.slice(0, 80)); continue; }
    const buf = Buffer.from(await res.arrayBuffer());
    if (buf.length < 15000) continue;
    const ext = (it.murl.split('?')[0].match(/\.(jpg|jpeg|png|webp)$/i) || [, 'jpg'])[1].toLowerCase();
    const f = `photos2/p${String(n).padStart(2, '0')}.${ext}`;
    fs.writeFileSync(f, buf);
    console.log(f, buf.length, it.title.slice(0, 40), '|', it.page.slice(0, 70));
    n++;
  } catch (e) { console.log('err', e.message.slice(0, 60)); }
}
await browser.close();
