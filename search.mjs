const q = process.argv[2];
const kind = process.argv[3] || 'web';
const url = kind === 'img'
  ? `https://cn.bing.com/images/search?q=${encodeURIComponent(q)}&form=HDRSC2&first=1`
  : `https://cn.bing.com/search?q=${encodeURIComponent(q)}&setlang=zh-Hans&ensearch=0`;
const res = await fetch(url, {
  headers: {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
    'Accept-Language': 'zh-CN,zh;q=0.9',
  },
});
const html = await res.text();
console.log('status', res.status, 'len', html.length);
const out = [];
if (kind === 'img') {
  for (const m of html.matchAll(/murl&quot;:&quot;(.*?)&quot;.*?turl&quot;:&quot;(.*?)&quot;/g)) out.push([m[1], m[2]]);
  if (!out.length) {
    for (const m of html.matchAll(/m="([^"]+)"/g)) {
      try { const j = JSON.parse(m[1].replace(/&quot;/g, '"')); if (j.murl) out.push([j.murl, j.turl]); } catch {}
    }
  }
  out.slice(0, 20).forEach((x, i) => console.log(i, x[0], '\n   ', x[1]));
} else {
  const items = html.match(/<li class="b_algo"[\s\S]*?<\/li>/g) || [];
  console.log('items', items.length);
  for (const it of items.slice(0, 12)) {
    const t = (it.match(/<h2[\s\S]*?<\/h2>/) || [''])[0].replace(/<[^>]+>/g, '');
    const u = (it.match(/href="(http[^"]+)"/) || ['', ''])[1];
    const p = (it.match(/<p[^>]*>[\s\S]*?<\/p>/) || [''])[0].replace(/<[^>]+>/g, '');
    console.log('T:', t, '\nU:', u, '\nP:', p.slice(0, 260), '\n---');
  }
}
