import { createRequire } from 'module';
const require = createRequire('D:/自己项目/henu-cli-河大校园/henu-cli/node_modules/');
const { chromium } = require('playwright-core');
import fs from 'fs';
import path from 'path';

const browser = await chromium.launch({
  executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  headless: true, args: ['--disable-gpu-sandbox'],
});
const page = await browser.newPage();
await page.goto('file:///D:/自己项目/henu-gate-3d/texgen.html');
const tex = await page.evaluate(() => window.makeAll());
fs.mkdirSync('D:/自己项目/henu-gate-3d/textures', { recursive: true });
for (const [name, dataUrl] of Object.entries(tex)) {
  const b64 = dataUrl.split(',')[1];
  const f = path.join('D:/自己项目/henu-gate-3d/textures', name + '.png');
  fs.writeFileSync(f, Buffer.from(b64, 'base64'));
  console.log(name, fs.statSync(f).size);
}
await browser.close();
