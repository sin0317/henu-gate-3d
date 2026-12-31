import { createRequire } from 'module';
const require = createRequire('D:/自己项目/henu-cli-河大校园/henu-cli/node_modules/');
const { chromium } = require('playwright-core');
import fs from 'fs';

const pages = [
  'https://www.henu.edu.cn/info/1067/1072.htm',
  'http://jjc.henu.edu.cn/info/1004/1003.htm',
  'https://news.henu.edu.cn/info/1012/107374.htm',
  'https://www.sohu.com/a/301073303_120066945',
];
const browser = await chromium.launch({ executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: true, args: ['--disable-gpu-sandbox'] });
const ctx = await browser.newContext({ locale: 'zh-CN', userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36' });
const all = [];
for (const url of pages) {
  const page = await ctx.newPage();
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 25000 });
    await page.waitForTimeout(1500);
    const imgs = await page.evaluate(() => [...document.querySelectorAll('img')].map(i => ({ src: i.currentSrc || i.src, w: i.naturalWidth, h: i.naturalHeight, alt: i.alt })));
    console.log('PAGE', url, imgs.length);
    for (const im of imgs) {
      if (!im.src || im.w < 250 || im.h < 150) continue;
      console.log('  ', im.w + 'x' + im.h, im.src.slice(0, 140), im.alt.slice(0, 30));
      all.push({ page: url, ...im });
    }
  } catch (e) { console.log('FAIL', url, e.message.slice(0, 80)); }
  await page.close();
}
fs.writeFileSync('photos/official-imgs.json', JSON.stringify(all, null, 1));
await browser.close();
