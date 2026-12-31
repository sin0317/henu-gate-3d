import { createRequire } from 'module';
const require = createRequire('D:/自己项目/henu-cli-河大校园/henu-cli/node_modules/');
const { chromium } = require('playwright-core');
import fs from 'fs';

const FPS = 30, DUR = 10, TOTAL = FPS * DUR;
const outDir = 'D:/自己项目/henu-gate-3d/video-frames';
fs.mkdirSync(outDir, { recursive: true });
for (const f of fs.readdirSync(outDir)) fs.unlinkSync(`${outDir}/${f}`);

const browser = await chromium.launch({
  executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: true,
  args: ['--disable-gpu-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
});
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
await page.goto('file:///D:/自己项目/henu-gate-3d/index.html#video', { waitUntil: 'load' });
await page.waitForFunction(() => document.getElementById('loading')?.classList.contains('hide'), null, { timeout: 30000 });
await page.waitForTimeout(400);
const t0 = Date.now();
for (let i = 0; i < TOTAL; i++) {
  const t = i / FPS;
  const dataUrl = await page.evaluate((tt) => window.__renderVideoFrame(tt), t);
  fs.writeFileSync(`${outDir}/f_${String(i).padStart(4, '0')}.jpg`, Buffer.from(dataUrl.split(',')[1], 'base64'));
  if (i % 60 === 0) console.log('frame', i, ((Date.now() - t0) / 1000).toFixed(1) + 's');
}
console.log('done', TOTAL, 'frames in', ((Date.now() - t0) / 1000).toFixed(1) + 's');
await browser.close();
