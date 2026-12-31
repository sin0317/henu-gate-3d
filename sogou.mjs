import fs from 'fs';
const q = process.argv[2];
const r = await fetch('https://www.sogou.com/web?query=' + encodeURIComponent(q), {
  headers: { 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36' },
});
const h = await r.text();
fs.writeFileSync('sogou.html', h);
const hs = [...h.matchAll(/<h3[\s\S]*?<\/h3>/g)];
console.log('status', r.status, 'len', h.length, 'h3', hs.length);
for (const m of hs.slice(0, 14)) {
  const seg = m[0];
  const t = seg.replace(/<[^>]+>/g, '').trim();
  const link = (seg.match(/href="([^"]+)"/) || ['', ''])[1];
  const after = h.slice(m.index, m.index + 1500).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 260);
  console.log('T:', t);
  console.log('L:', link);
  console.log('P:', after);
  console.log('---');
}
