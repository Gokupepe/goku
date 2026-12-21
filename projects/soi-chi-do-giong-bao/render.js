// Chụp từng khung hình (30fps, 1080x1920) các cảnh HTML, điều khiển thời gian bằng currentTime của CSS animation.
// Chạy: node render.js out/html out/fr
const {chromium} = require('playwright'); const path = require('path'); const fs = require('fs');
const [htmlDir, frDir] = process.argv.slice(2).map(p => path.resolve(p));
const D = JSON.parse(fs.readFileSync(path.join(htmlDir, 'durs.json')));
fs.mkdirSync(frDir, {recursive: true});
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 540, height: 960}, deviceScaleFactor: 2});
  let n = 0;
  for (let i = 0; i < D.length; i++) {
    await p.goto('file://' + path.join(htmlDir, `s${i}.html`)); await p.waitForTimeout(600);
    for (let f = 0; f < Math.round(D[i] * 30); f++) {
      await p.evaluate(t => document.getAnimations().forEach(a => { a.pause(); a.currentTime = t; }), f * 1000 / 30);
      await p.screenshot({path: path.join(frDir, String(n++).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 92});
    }
    console.log('cảnh', i, 'xong', n);
  }
  await b.close();
})();
