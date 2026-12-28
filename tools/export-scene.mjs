// Dumps the boat from index.html to blender/ocean-spirit-scene.json, the input of blender/ocean-spirit-render.py.
// Run after changing the model and before rendering:  npm run export-scene [-- other-file.json]
// ONLINE=1 loads the Kaushan Script font for the boat's name; without it a fallback font is drawn on the hull.
// The render script picks textures by number (t0/t1 hull sides, t2 transom, t4 teak), so the order here matters.
import { writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { openPage, root } from './browser.mjs';

const target = process.argv[2] ? resolve(process.argv[2]) : join(root, 'blender/ocean-spirit-scene.json');
const { browser, page, errors } = await openPage('index.html');
await page.evaluate(() => document.fonts.ready);
const data = await page.evaluate(() => {
  const mats = [], texs = [], meshes = [], matId = new Map(), texId = new Map();
  const round = (v, d) => Math.round(v * d) / d;
  const tex = (t) => {
    if (!t?.image?.toDataURL) return null;
    if (!texId.has(t.image)) { texId.set(t.image, `t${texs.length}`); texs.push({ id: `t${texs.length}`, data: t.image.toDataURL() }); }
    return texId.get(t.image);
  };
  const material = (m) => {
    if (!matId.has(m.uuid)) {
      matId.set(m.uuid, `m${mats.length}`);
      mats.push({ id: `m${mats.length}`, color: m.color.getHexString(), rough: m.roughness ?? 0.6, metal: m.metalness ?? 0,
        map: tex(m.map), alpha: !!(m.alphaTest || (m.transparent && m.map)), opacity: m.opacity });
    }
    return matId.get(m.uuid);
  };
  // undo the simulator's roll and heave: export the boat upright, in model coordinates
  ship.position.set(PIV.x, PIV.y, 0); ship.rotation.set(0, 0, 0); ship.updateMatrixWorld(true);
  for (const [grp, group] of Object.entries(G)) group.traverse((o) => {
    if (!o.isMesh) return;
    const g = o.geometry, p = g.attributes.position, uv = g.attributes.uv, v = new THREE.Vector3(), P = [];
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); P.push(round(v.x, 1e4), round(v.y, 1e4), round(v.z, 1e4)); }
    const I = g.index ? Array.from(g.index.array) : Array.from({ length: p.count }, (_, i) => i);
    const list = Array.isArray(o.material) ? o.material : [o.material];
    const parts = g.groups.length && Array.isArray(o.material) ? g.groups : [{ start: 0, count: I.length, materialIndex: 0 }];
    const groups = parts.filter((q) => list[q.materialIndex]).map((q) => ({ s: q.start, c: q.count, m: material(list[q.materialIndex]) }));
    meshes.push({ grp, P, U: uv ? Array.from(uv.array, (x) => round(x, 1e4)) : null, I, groups });
  });
  return { mats, texs, meshes };
});
await browser.close();
if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
writeFileSync(target, JSON.stringify(data));
console.log(`${data.meshes.length} meshes, ${data.mats.length} materials, ${data.texs.length} textures -> ${target}`);
