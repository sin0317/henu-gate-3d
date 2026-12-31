import { createRequire } from 'module';
const require = createRequire('D:/自己项目/henu-cli-河大校园/henu-cli/node_modules/');
const { chromium } = require('playwright-core');
import fs from 'fs';

const query = process.argv[2] || '河南大学 明伦校区 南门 校门';
const browser = await chromium.launch({
  executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: true,
  args: ['--disable-gpu-sandbox'],
});
const ctx = await browser.newContext({
  locale: 'zh-CN',
  userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
  viewport: { width: 1366, height: 900 },
});
const page = await ctx.newPage();
await page.goto('https://cn.bing.com/', { waitUntil: 'domcontentloaded', timeout: 30000 });
await page.waitForTimeout(1500);
await page.fill('textarea#sb_form_q, input[name="q"]', query);
await page.keyboard.press('Enter');
await page.waitForTimeout(3500);
const results = await page.evaluate(() => {
  return [...document.querySelectorAll('li.b_algo')].slice(0, 12).map(li => ({
    title: li.querySelector('h2')?.innerText?.trim(),
    href: li.querySelector('h2 a')?.href,
    text: li.innerText.replace(/\s+/g, ' ').slice(0, 300),
  }));
});
console.log(JSON.stringify(results, null, 1));
fs.writeFileSync('search-results.json', JSON.stringify(results, null, 1));
await page.screenshot({ path: 'search-page.png' });
await browser.close();
