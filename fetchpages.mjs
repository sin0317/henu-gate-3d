import { createRequire } from 'module';
const require = createRequire('D:/自己项目/henu-cli-河大校园/henu-cli/node_modules/');
const { chromium } = require('playwright-core');
import fs from 'fs';

const urls = [
  'https://www.henu.edu.cn/info/1067/1072.htm',
  'http://jjc.henu.edu.cn/info/1004/1003.htm',
  'https://news.henu.edu.cn/info/1012/107374.htm',
  'https://xyh.henu.edu.cn/sjhd/mdxr/show-4412.html',
  'https://www.sohu.com/a/301073303_120066945',
];
const browser = await chromium.launch({
  executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: true,
  args: ['--disable-gpu-sandbox'],
});
const ctx = await browser.newContext({ locale: 'zh-CN', userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0.0.0 Safari/537.36' });
let out = '';
for (const url of urls) {
  const page = await ctx.newPage();
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 25000 });
    await page.waitForTimeout(1200);
    const title = await page.title();
    const text = await page.evaluate(() => {
      document.querySelectorAll('script,style,nav,header,footer').forEach(n => n.remove());
      return (document.body?.innerText || '').replace(/\n{2,}/g, '\n').trim();
    });
    out += `\n\n========== ${title} | ${url} ==========\n${text.slice(0, 4500)}\n`;
    console.log('fetched', url, text.length);
  } catch (e) { console.log('FAIL', url, e.message.slice(0, 100)); }
  await page.close();
}
fs.writeFileSync('gate-sources.txt', out);
await browser.close();
