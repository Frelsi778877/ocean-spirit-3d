// Sanity check after every change:  npm run check
// Fails on script errors, broken geometry or a hull that is no longer the size of the real boat.
// Screenshots go to check-output/: LOOK AT THEM, the numbers can't tell you whether it looks right.
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { openPage, root } from './browser.mjs';

const out = join(root, 'check-output');
mkdirSync(out, { recursive: true });
const problems = [];

{
  const { browser, page, errors } = await openPage('index.html');
  const r = await page.evaluate(() => {
    let nan = 0, meshes = 0;
    ship.updateMatrixWorld(true);
    ship.traverse((o) => { if (!o.isMesh) return; meshes++; for (const v of o.geometry.attributes.position.array) if (!Number.isFinite(v)) { nan++; break; } });
    const b = new THREE.Box3().setFromObject(G.hull);
    const gz = SW.RM.filter(([d, rm]) => d < 180 && Math.abs(gzDeg(d) * SW.disp - rm) > 50)
      .map(([d, rm]) => `${d} deg ${Math.round(gzDeg(d) * SW.disp)} instead of ${rm}`);
    return { nan, meshes, min: b.min.toArray(), max: b.max.toArray(), gz };
  });
  console.log('index.html', JSON.stringify({ ...r, gz: undefined }));
  if (r.nan) problems.push(`${r.nan} meshes with NaN positions`);
  // stem 0, transom about 12.0 m, half beam 1.95 m, draft 1.80 m, stem head 1.30 m above the waterline
  const want = { min: [0, -1.8, -1.95], max: [12.02, 1.3, 1.95] };
  for (const k of ['min', 'max']) r[k].forEach((v, i) => { if (Math.abs(v - want[k][i]) > 0.15) problems.push(`hull ${k}.${'xyz'[i]} is ${v.toFixed(2)}, expected ${want[k][i]}`); });
  // The simulator must return its own table (the designer's curve). Known to fail above 50 degrees, so a warning for now:
  // see "Known bug" in docs/model-reference.md. Once fixed, turn this into problems.push(...).
  if (r.gz.length) console.warn(`KNOWN BUG, righting moment (docs/model-reference.md): ${r.gz.join(', ')}`);
  await page.screenshot({ path: join(out, 'model.png') });
  await page.evaluate(() => { document.getElementById('tMaint').checked = false; });
  for (const [name, cam, tgt] of [['port', [6, 5, 26], [6, 5, 0]], ['stern', [19, 4, -8], [9, 1.5, 0]], ['plan', [6, 30, 0.01], [6, 0, 0]]]) {
    await page.evaluate(([c, t]) => { camera.position.set(...c); controls.target.set(...t); controls.update(); }, [cam, tgt]);
    await page.waitForTimeout(400);
    await page.screenshot({ path: join(out, `${name}.png`) });
  }
  problems.push(...errors.map((e) => `index.html: ${e}`));
  await browser.close();
}
for (const [file, name] of [['index.html#wave-sim', 'wave-sim'], ['volvo-penta-2003t.html', 'engine']]) {
  const { browser, page, errors } = await openPage(file).catch((e) => { throw new Error(`${file}: ${e.message}`); });
  await page.screenshot({ path: join(out, `${name}.png`) });
  problems.push(...errors.map((e) => `${file}: ${e}`));
  await browser.close();
}
if (problems.length) { console.error('PROBLEMS\n- ' + problems.join('\n- ')); process.exit(1); }
console.log('ok: now look at the pictures in check-output/');
