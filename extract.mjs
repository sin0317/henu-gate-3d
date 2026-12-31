import { createRequire } from 'module';
const require = createRequire('D:/自己项目/henu-cli-河大校园/henu-cli/node_modules/');
const { chromium } = require('playwright-core');
import fs from 'fs';

const thr = Number(process.argv[2] || 102), warmThr = Number(process.argv[3] || 16);
const browser = await chromium.launch({ executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: true, args: ['--disable-gpu-sandbox', '--allow-file-access-from-files'] });
const page = await browser.newPage();
await page.goto('file:///D:/自己项目/henu-gate-3d/extract.html');
const res = await page.evaluate(([a, b]) => window.extract(a, b), [thr, warmThr]);
console.log('box', res.box, 'size', res.w, res.h);
fs.writeFileSync('D:/自己项目/henu-gate-3d/calligraphy.png', Buffer.from(res.dataUrl.split(',')[1], 'base64'));
fs.writeFileSync('D:/自己项目/henu-gate-3d/calligraphy-preview.png', Buffer.from(res.preview.split(',')[1], 'base64'));
fs.writeFileSync('D:/自己项目/henu-gate-3d/calligraphy-data.js', 'window.CALLIGRAPHY_DATA=' + JSON.stringify(res.dataUrl) + ';');
await browser.close();
