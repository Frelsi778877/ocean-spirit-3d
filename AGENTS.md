# ocean-spirit-3d: instructions for any AI agent or developer

An interactive three.js model of **Ocean Spirit** (Shearwater 39, sail no. SA32A), Michael's boat, with a wave roll simulator,
and a separate model of her engine. `GEMINI.md` and `CLAUDE.md` only point here.

**This repo is public.** Never commit addresses of his home network, passwords, scans of manuals or drawings, or private photos.

| File | What |
|---|---|
| `index.html` | The boat, maintenance pins and wave simulator: one file, no build. Version number in the left panel (`EXTERIOR v1.3`) |
| `volvo-penta-2003t.html` | The engine (Volvo Penta 2003T with MS2B gearbox), also one file |
| `docs/model-reference.md` | **Read before changing geometry, livery or physics:** measurements, sources, model details, known gaps |
| `blender/` | Scene dump and Cycles render script for photorealistic pictures |
| `tools/` | `check` and `export-scene`, see below |
| `images/` | Renders and screenshots used in the README |

## Changing the model
1. Read the part of `docs/model-reference.md` that applies.
2. Edit `index.html`. Use the helpers that are there (`sheer`, `deckY`, `Bs`, `roofTop`, `cyl`, `tube`, `box`, `gridMesh`) so parts follow the hull.
3. `npm run check`, then **look at the pictures in `check-output/`**. Compare with photos of the boat if Michael gave any.
4. Raise the version in the left panel and update `docs/model-reference.md` in the same commit.

```bash
npm install && npx playwright install chromium   # once; or set CHROME=/path/to/chrome and skip the second part
npm run check                                     # script errors, hull size, stability figures, screenshots
npm run export-scene                              # after a geometry change, before rendering in Blender
```
Tools only: the model needs nothing installed. three.js stays at r128, because newer versions changed the lighting and colours and dropped the plain script files.

## Rendering in Blender
```bash
ONLINE=1 npm run export-scene     # ONLINE=1 loads the script font for the boat's name
cd blender && blender -b -P ocean-spirit-render.py -- 400 300 16 preview.png    # always preview first
```
Final quality is 1600 × 1200 at 96 samples, about 4 minutes on two CPU cores. Without Blender: `pip install bpy`, then
`python ocean-spirit-render.py W H SAMPLES out.png`. Camera settings are in `docs/model-reference.md`.

## What Michael insists on
- **Accuracy against his photos and the sail plan matters more than speed.** Measure, don't estimate by eye: scale the drawing or photo to 12.0 m hull length.
- Six oval portholes per side, and the mast in its right place among them. He rejected a version that got this wrong.
- Livery and fittings only from photos of Ocean Spirit herself. Sister ships (Freyja, Shoestring, Bagheera) are for hull shape only.
- The boat is Ocean Spirit. "Tao Men" in old files was a mistake.
- The engine must match the photos of a real 2003T with MS2B; he rejected versions that didn't.
- He is a senior developer: short answers, and carry the work through to commit and push. Git identity: `Frelsi778877 <mjleppan@gmail.com>`.

## Open work
- **Bug, not fixed yet:** the righting-arm curve is wrong above 50° of heel. See "Known bug" in `docs/model-reference.md`.
- Interior model (planned after the exterior). Hull sections need a lines plan.
- The known gaps at the end of `docs/model-reference.md`.
- Putting the engine into the boat; pins fed with live data inside his boat app (private repo `sw39-inventory`, `docs/3d-model.md`).
- A Unity + Crest version of the wave simulator was considered, not decided.
