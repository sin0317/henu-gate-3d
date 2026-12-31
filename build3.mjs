import fs from 'fs';
const base = 'D:/自己项目/千里江山/node_modules/three/';
const three = fs.readFileSync(base + 'build/three.module.min.js', 'utf8');
const bgu = fs.readFileSync(base + 'examples/jsm/utils/BufferGeometryUtils.js', 'utf8');
const gltf = fs.readFileSync(base + 'examples/jsm/loaders/GLTFLoader.js', 'utf8');
const glb = fs.readFileSync('D:/自己项目/henu-gate-3d/gate.glb').toString('base64');

for (const [name, s] of [['three', three], ['bgu', bgu], ['gltf', gltf]]) {
  if (/<\/script/i.test(s)) throw new Error(name + ' contains </script');
}
let html = fs.readFileSync('D:/自己项目/henu-gate-3d/app3.html', 'utf8');
const put = (marker, text) => {
  if (!html.includes(marker)) throw new Error('missing ' + marker);
  html = html.replace(marker, () => text);
};
put('<!--THREE-->', three);
put('<!--BGU-->', bgu);
put('<!--GLTF-->', gltf);
put('<!--GLB-->', glb);
fs.writeFileSync('D:/自己项目/henu-gate-3d/index.html', html);
console.log('built index.html', (html.length / 1024 / 1024).toFixed(2), 'MB');
