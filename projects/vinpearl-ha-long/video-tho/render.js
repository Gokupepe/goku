// Chụp từng khung hình 30fps của out/video.html bằng tick(t). Chạy: node render.js [from_s to_s] (mặc định cả video)
// Thêm đối số "still t1,t2,..." để chụp ảnh kiểm tra.
const {chromium} = require('playwright'); const path = require('path'); const fs = require('fs');
const OUT = path.join(__dirname, 'out'); const FR = path.join(OUT, 'fr'); fs.mkdirSync(FR, {recursive: true});
const T = JSON.parse(fs.readFileSync(path.join(OUT, 'sfx.json'))).total;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 540, height: 960}, deviceScaleFactor: 2});
  await p.goto('file://' + path.join(OUT, 'video.html')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);
  if (process.argv[2] === 'still') {
    for (const t of process.argv[3].split(',').map(Number)) {
      await p.evaluate(t => tick(t), t);
      await p.screenshot({path: path.join(OUT, `still_${t.toFixed(1)}.jpg`), type: 'jpeg', quality: 85});
    }
  } else {
    const N = Math.round(T * 30);
    for (let f = 0; f < N; f++) {
      await p.evaluate(t => tick(t), f / 30);
      await p.screenshot({path: path.join(FR, String(f).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 90});
      if (f % 300 === 0) console.log(f, '/', N);
    }
  }
  await b.close();
})();
