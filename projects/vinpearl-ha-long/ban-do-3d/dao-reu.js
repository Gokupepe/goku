// Đảo Rều + Vinpearl Resort & Spa Hạ Long, dựng theo 2 ảnh flycam người dùng gửi (mặt trước, mặt sau).
// Hệ trục: x = đông, z = nam (−z hướng về đất liền Bãi Cháy). Đơn vị tự do, cả nhóm được thu nhỏ bằng SCALE.
// Hình khối mô phỏng gần đúng theo ảnh, không phải bản vẽ kiến trúc.
import * as THREE from "three";

export const SCALE = 0.8;
const TAU = Math.PI * 2;

function add(parent, geo, mat, shadow = true) { const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = shadow; parent.add(m); return m; }
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .75, ...o });

// Ô cửa sổ lặp lại: tường trắng, cửa kính xanh xám, ban công
function facadeTex(floors, cols, arcade = false) {
  const c = document.createElement("canvas"); c.width = 64; c.height = 64; const g = c.getContext("2d");
  g.fillStyle = "#f8f6f0"; g.fillRect(0, 0, 64, 64);
  g.fillStyle = "#8496ab"; g.fillRect(21, 16, 22, 30);
  g.fillStyle = "#e6e9ec"; g.fillRect(16, 46, 32, 4);           // ban công
  g.fillStyle = "#ffffff"; g.fillRect(31, 16, 2, 30);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(cols, floors); t.anisotropy = 4;
  return t;
}
function wallMat(floors, cols) { return std("#ffffff", { map: facadeTex(floors, cols), roughness: .6 }); }
const SLATE = std("#4c525b", { roughness: .55 }), WHITE = std("#f8f6f0", { roughness: .6 });
const GREENROOF = std("#4fae4a", { roughness: .6 });

// Khối nhà có mái dốc kiểu Pháp (mansard): thân + mái cụt 4 mặt
function wing(parent, { x, z, w, d, h, rot = 0, floors, cols, roof = .22 }) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = rot; parent.add(g);
  const side = wallMat(floors, cols), end = wallMat(floors, Math.max(2, Math.round(cols * d / w)));
  add(g, new THREE.BoxGeometry(w, h, d), [end, end, WHITE, WHITE, side, side]).position.y = h / 2;
  const rg = new THREE.Group(); rg.scale.set(w * 1.02, roof, d * 1.02); rg.position.y = h + roof / 2; g.add(rg);
  const kr = Math.min(.7, 1 - Math.min(.3, roof / Math.min(w, d)));
  add(rg, new THREE.CylinderGeometry(Math.SQRT1_2 * kr, Math.SQRT1_2, 1, 4, 1), SLATE).rotation.y = Math.PI / 4;
  // cửa mái (dormer) dọc hai mặt dài
  const n = Math.max(2, Math.floor(w / .2));
  for (let k = 0; k < n; k++) for (const s of [-1, 1]) {
    const dm = add(g, new THREE.ConeGeometry(.05, .09, 4), SLATE); dm.rotation.y = Math.PI / 4;
    dm.position.set(-w / 2 + (k + .5) * w / n, h + roof * .55, s * d * .46);
  }
  return g;
}
// Tháp tròn có mái nón thấp xám (rotunda)
function rotunda(parent, x, z, r, h, floors) {
  const t = facadeTex(floors, Math.round(TAU * r / .13));
  add(parent, new THREE.CylinderGeometry(r, r, h, 32, 1, true), std("#ffffff", { map: t, roughness: .6, side: THREE.DoubleSide })).position.set(x, h / 2, z);
  add(parent, new THREE.CylinderGeometry(r * 1.04, r * 1.04, .03, 32), WHITE).position.set(x, h + .015, z);
  add(parent, new THREE.ConeGeometry(r * 1.12, r * .55, 32), SLATE).position.set(x, h + .03 + r * .275, z);
  add(parent, new THREE.CylinderGeometry(r * .12, r * .12, r * .25, 12), WHITE).position.set(x, h + r * .62, z);
}
function turret(parent, x, z, r, h) {
  add(parent, new THREE.CylinderGeometry(r, r, h, 12), WHITE).position.set(x, h / 2, z);
  add(parent, new THREE.ConeGeometry(r * 1.2, r * 3.2, 12), SLATE).position.set(x, h + r * 1.6, z);
}
function flatShape(pts) { const s = new THREE.Shape(); pts.forEach(([x, z], i) => i ? s.lineTo(x, z) : s.moveTo(x, z)); return s; }
function slab(parent, pts, depth, mat, y = 0, smooth = true) {
  let shape = flatShape(pts);
  if (smooth) { const cr = new THREE.CatmullRomCurve3(pts.map(([x, z]) => new THREE.Vector3(x, z, 0)), true, "centripetal"); shape = flatShape(cr.getPoints(pts.length * 8).map(p => [p.x, p.y])); }
  const m = add(parent, new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false }), mat);
  m.rotation.x = Math.PI / 2; m.position.y = y + depth; return m;
}
function rocks(parent, path, step, rng, size = .07) {
  const cr = new THREE.CatmullRomCurve3(path.map(([x, z]) => new THREE.Vector3(x, 0, z)));
  const n = Math.round(cr.getLength() / step), geo = new THREE.DodecahedronGeometry(1, 0);
  const im = new THREE.InstancedMesh(geo, std("#8f8b82", { roughness: .95 }), n * 2), o = new THREE.Object3D();
  for (let k = 0; k < n * 2; k++) {
    const p = cr.getPointAt((k >> 1) / n), s = size * (.7 + .6 * rng());
    o.position.set(p.x + (rng() - .5) * .06, .03 + (k & 1) * .04, p.z + (rng() - .5) * .06);
    o.scale.set(s, s * .7, s); o.rotation.set(rng() * 3, rng() * 3, 0); o.updateMatrix(); im.setMatrixAt(k, o.matrix);
  }
  im.castShadow = im.receiveShadow = true; parent.add(im);
}
function hut(parent, x, z, w, d, roofCol = SLATE) { // nhà trên mặt nước: sàn, cột, thân, mái 4 mặt
  add(parent, new THREE.BoxGeometry(w * 1.15, .03, d * 1.15), std("#9a7b5a")).position.set(x, .09, z);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(parent, new THREE.CylinderGeometry(.012, .012, .1, 6), std("#6b5440")).position.set(x + sx * w * .5, .04, z + sz * d * .5);
  add(parent, new THREE.BoxGeometry(w, .1, d), WHITE).position.set(x, .155, z);
  const rg = new THREE.Group(); rg.position.set(x, .28, z); rg.scale.set(w * 1.15, .14, d * 1.15); parent.add(rg);
  add(rg, new THREE.ConeGeometry(Math.SQRT1_2, 1, 4), roofCol).rotation.y = Math.PI / 4;
}

export function buildReu(scene, rng) {
  const G = new THREE.Group(); G.scale.setScalar(SCALE); scene.add(G);

  // ---- hình dáng đảo (bãi cát + kè), theo ảnh: dài đông–tây, mũi cát dài phía tây nam ----
  const ISLAND = [[-3.35, 1.0], [-2.7, .62], [-2.1, .2], [-1.75, -.45], [-1.0, -.85], [0, -.95], [1.0, -.85], [1.75, -.62],
    [2.35, -.45], [2.5, -.05], [2.15, .65], [1.45, 1.45], [.4, 1.85], [-.7, 1.85], [-1.5, 1.55], [-2.2, 1.25], [-3.0, 1.18]];
  slab(G, ISLAND, .1, std("#f1ead6", { roughness: .95 }));
  const LAWN = [[-1.6, -.5], [-.9, -.75], [.9, -.75], [1.6, -.55], [2.15, -.3], [1.9, .45], [1.25, 1.2], [.25, 1.4], [-.85, 1.32], [-1.65, .98], [-2.05, .38]];
  slab(G, LAWN, .06, std("#6da552", { roughness: .9 }), .1);

  // kè đá: lưỡi liềm phía bắc, đoạn đầu mũi tây và chân Pavilion
  rocks(G, [[-1.8, -.42], [-1.0, -.9], [0, -1.0], [1.0, -.9], [1.75, -.67], [2.4, -.5]], .06, rng);
  rocks(G, [[-1.55, 1.58], [-2.0, 1.4], [-2.5, 1.3]], .06, rng, .06);

  // ---- cầu tàu phía đông: đường kè ra nhà đón khách mái xanh lá, tàu cao tốc đậu ----
  add(G, new THREE.BoxGeometry(1.1, .08, .16), std("#d9d3c4")).position.set(2.95, .1, -.62);
  rocks(G, [[2.45, -.52], [3.45, -.72]], .06, rng, .05);
  add(G, new THREE.BoxGeometry(.55, .14, .34), WHITE).position.set(3.55, .19, -.75);
  add(G, new THREE.BoxGeometry(.6, .03, .38), GREENROOF).position.set(3.55, .275, -.75);
  add(G, new THREE.BoxGeometry(.7, .04, .12), std("#d9d3c4")).position.set(3.55, .1, -1.0);
  for (const bx of [3.3, 3.75]) { const b = add(G, new THREE.BoxGeometry(.32, .05, .1), WHITE); b.position.set(bx, .07, -1.12); add(G, new THREE.BoxGeometry(.14, .05, .08), std("#24364d")).position.set(bx, .11, -1.12); }
  // nhà thấp mái xanh lá phía đông hồ
  add(G, new THREE.BoxGeometry(.75, .16, .42), WHITE).position.set(1.75, .24, .02);
  add(G, new THREE.BoxGeometry(.8, .035, .47), GREENROOF).position.set(1.75, .335, .02);

  // ---- vườn và đài phun nước phía bắc (mặt hướng đất liền) ----
  add(G, new THREE.BoxGeometry(.5, .012, .55), std("#e8e3d6")).position.set(0, .165, -.55);
  add(G, new THREE.CylinderGeometry(.1, .1, .03, 24), std("#6fd3ea", { roughness: .1 })).position.set(0, .18, -.6);
  for (const s of [-1, 1]) for (let k = 0; k < 3; k++) add(G, new THREE.BoxGeometry(.14, .035, .06), std("#3f7d3a")).position.set(s * (.36 + k * .17), .18, -.5 - k * .06);

  // ---- khách sạn ----
  const H = new THREE.Group(); H.position.y = .16; G.add(H);
  wing(H, { x: 0, z: -.12, w: 2.0, d: .36, h: .62, floors: 8, cols: 22, roof: .1 });           // khối chính
  wing(H, { x: 0, z: .02, w: .55, d: .34, h: .58, floors: 7, cols: 6, roof: .09 });           // khối sảnh giữa nhô ra
  rotunda(H, -1.02, -.06, .24, .72, 9); rotunda(H, 1.02, -.06, .24, .72, 9);              // 2 tháp tròn lớn
  rotunda(H, 0, .0, .15, .74, 9);                                                           // vòm nhỏ giữa
  wing(H, { x: -1.58, z: .3, w: .95, d: .32, h: .42, rot: .62, floors: 6, cols: 10 });         // cánh tây (mở về phía nam)
  wing(H, { x: 1.58, z: .3, w: .95, d: .32, h: .42, rot: -.62, floors: 6, cols: 10 });         // cánh đông
  wing(H, { x: -1.95, z: .72, w: .38, d: .36, h: .38, rot: .62, floors: 5, cols: 4, roof: .18 });
  wing(H, { x: 1.95, z: .72, w: .38, d: .36, h: .38, rot: -.62, floors: 5, cols: 4, roof: .18 });
  for (const [x, z] of [[-1.3, .02], [1.3, .02], [-2.12, .58], [2.12, .58]]) turret(H, x, z, .045, .5);

  // ---- phía nam: hồ bơi lớn tự do + chòi Pool Bar + hồ nhỏ, sân lát, lối đi ----
  slab(G, [[-.45, .78], [.6, .72], [1.15, .95], [1.05, 1.28], [.2, 1.36], [-.55, 1.2]], .012, std("#ece6d8"), .16);
  slab(G, [[-.35, .86], [.6, .82], [1.02, 1.0], [.95, 1.2], [.2, 1.27], [-.45, 1.15]], .014, std("#25b6ee", { roughness: .08, emissive: "#0b6c9a", emissiveIntensity: .25 }), .17, true);
  add(G, new THREE.CylinderGeometry(.09, .09, .07, 20), WHITE).position.set(.25, .22, 1.28);
  add(G, new THREE.ConeGeometry(.13, .07, 20), SLATE).position.set(.25, .29, 1.28);
  slab(G, [[-.25, .48], [.15, .45], [.25, .6], [-.1, .7], [-.35, .62]], .014, std("#25b6ee", { roughness: .08, emissive: "#0b6c9a", emissiveIntensity: .25 }), .17, true);
  const path = new THREE.CatmullRomCurve3([[-1.4, 1.0], [-.8, 1.38], [.2, 1.48], [1.2, 1.3], [1.8, .6]].map(([x, z]) => new THREE.Vector3(x, .175, z)));
  add(G, new THREE.TubeGeometry(path, 60, .025, 4), std("#ece6d8"), false).scale.y = .3;
  // dù cỏ trên bãi cát phía nam
  for (let k = 0; k < 16; k++) {
    const u = k / 15, x = -.9 + u * 2.6, z = 1.72 - .25 * Math.pow(u - .4, 2) * 4 - (u > .7 ? (u - .7) * 1.6 : 0);
    add(G, new THREE.CylinderGeometry(.006, .006, .09, 4), std("#7a6040")).position.set(x, .145, z);
    add(G, new THREE.ConeGeometry(.055, .04, 8), std("#c9a35a", { roughness: 1 })).position.set(x, .2, z);
  }

  // ---- phía tây: mũi cát, sân xanh, cột đèn, dây phao, Pavilion trên mặt nước + dãy chòi ----
  const court = add(G, new THREE.BoxGeometry(.34, .01, .2), std("#2f7fd0")); court.position.set(-2.35, .105, .62); court.rotation.y = .5;
  add(G, new THREE.CylinderGeometry(.012, .012, .7, 6), std("#cfcfcf")).position.set(-2.85, .45, .95);
  for (let k = 0; k < 14; k++) { const a = Math.PI * (.55 + k / 13 * .6); add(G, new THREE.SphereGeometry(.018, 6, 4), std("#f07a2a")).position.set(-2.4 + Math.cos(a) * 1.0, .02, .2 - Math.sin(a) * .9 + 1.3); }
  add(G, new THREE.BoxGeometry(.08, .03, .5), std("#9a7b5a")).position.set(-1.75, .09, 1.75);
  hut(G, -1.85, 2.08, .62, .4);                                                             // Pavilion
  add(G, new THREE.BoxGeometry(1.15, .025, .07), std("#9a7b5a")).position.set(-2.75, .09, 2.08);
  for (const x of [-2.4, -2.8, -3.2]) hut(G, x, 2.08, .2, .2);

  // ---- cây xanh ----
  const treeM = std("#2f6b34", { roughness: .9 });
  for (let k = 0; k < 70; k++) {
    const [x, z] = LAWN[Math.floor(rng() * LAWN.length)], f = .55 + rng() * .4;
    const px = x * f + (rng() - .5) * .3, pz = z * f + (rng() - .5) * .3 + .15;
    if (Math.abs(px) < 1.25 && pz > -.45 && pz < .5) continue;              // tránh thân khách sạn
    if (px > -.6 && px < 1.2 && pz > .7 && pz < 1.4) continue;              // tránh hồ bơi
    const tr = add(G, new THREE.SphereGeometry(.05 + rng() * .03, 8, 6), treeM); tr.position.set(px, .2, pz); tr.scale.y = 1.3;
  }
  return { group: G, pier: new THREE.Vector3(3.3 * SCALE, 0, -1.25 * SCALE) };
}
