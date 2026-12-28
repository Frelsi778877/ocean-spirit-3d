# Ocean Spirit model reference

## The boat
Shearwater 39, designed by Dudley Dix, built by Nebe Boatworks, Cape Town. Masthead cutter with double spreaders, bowsprit with
bobstay and running backstays. LOD 12.00 m · LWL 10.30 m · beam 3.90 m · draft 1.80 m · displacement 9 800 kg · ballast 3 800 kg.

## Sources
- **Profile:** the Dudley Dix sail plan (drawing 1, 1:25), scaled at hull length 12.0 m.
- **Details:** Michael's photos of Ocean Spirit: on the hard, in marinas, sailing, on deck.
- **Hull sections:** published dimensions and sister ships (Freyja, Shoestring, Bagheera). Parametric, no lines plan available.
- **Cockpit shape and materials:** an aerial photo of a sister ship.

## Coordinates
Metres. `x` runs aft from the stem head (transom top ≈ 12.0), `y` up from the waterline, `z` to port. Blender: (x, −z, y).
Everything on the boat is in the groups `G.hull`, `deck`, `rig`, `canvas`, `gear` and `net`, inside `ship`, which the simulator rolls and lifts.

## Measured positions
| What | Where |
|---|---|
| Coachroof | x 3.28 → 8.9, near-square front |
| Portholes, six ovals per side | x 3.78 / 4.71 / 5.63 / 6.53 / 7.46 / 8.34 |
| Mast | x 4.9 |
| Freeboard | 1.30 at the stem head, lowest ≈ 0.97 around x 8.5 |
| Keel | root x 4.40 → 8.07, tip 5.63 → 8.07 at −1.80, vertical trailing edge |
| Skeg | x 10.2 → 11.5 |
| Rudder | hung on the transom behind the skeg, stock up the transom face |
| Cockpit | horseshoe from x 8.9, round footwell, pedestal at its forward end |

## Livery and fit-out
- **Hull:** white, red antifouling, navy boot stripe, navy cove line ending in an arrow at the bow.
- **Lettering:** black script "Ocean Spirit" (Kaushan Script) on both bows, "SA32A" on both quarters, "OceanSpirit" on the transom.
- **Canvas:** navy: lazy-bag with the name, dodger, UV covers on the headsails.
- **Stern:** stainless arch with solar panel and Garmin radome, wind generator on a pole, outboard on the pushpit, orange lifebuoy.
- **Deck:** teak; windlass, teak forehatch, liferaft canister, butterfly skylight aft of the mast with stainless bars, dorades with guards, teak handrails, mast pulpits.
- **Rails:** netting on lifelines, pulpit and pushpit; double-rail pulpit.
- **Cockpit:** wooden wheel, chartplotter hood on the pedestal.
- **Winches:** coachroof pair x 8.65 (companionway); electric Lewmar EVO primaries x 9.15 on the coaming; manual Lewmar pair x 10.9; one on the mast.

## Maintenance pins
- `MAINT`: the items `[id, item, status, lastDone, note]`, a snapshot dated `MAINT_DATE` from the owner's private maintenance app.
- `MLOC`: the pins `[label, [x,y,z], [item ids]]`, placed with the model's own helpers. 36 pins, 40 exterior items.
- Colour is the worst status at that spot: red to do, amber attention, grey unchecked, green done. Pins hidden by the hull, deck, canvas or rig fade.
- Spots assumed, because the part isn't modelled: bow cleats, stern cleat (starboard rail), danbuoy (starboard pushpit), steering quadrant (under the aft cockpit), autohelm (aft cockpit, port of centre).
- To refresh: replace `MAINT` and `MAINT_DATE`, and add an `MLOC` entry for any new item. How to get the data is in the private app repo (`docs/3d-model.md`).

## Wave roll simulator
Opened with "Wave sim" or `#wave-sim`. The equation, sea and breaking-wave rules are summed up in the README. Details:
- **Stability data:** the designer's curve for the Shearwater 39 (dixdesign.com/sh39sta.htm), read every 10° and pinned to the published
  righting moments 6 464 / 8 683 / 6 800 kg·m at 30 / 60 / 90°. Vanishing stability ≈ 142°, GM ≈ 1.26 m, largest arm ≈ 0.91 m near 70°, capsize screening 1.84.
- **Roll:** gyradius 1.95 m including rig and added mass, natural period ≈ 3.5 s. Extra quadratic damping past 80° (mast in the water). Heave and pitch follow the surface with 0.2 s lag.
- **Breaker:** half-sine impulse 0.14·ρg·H²·LWL × |sin heading|. 30 % of LOA (3.6 m) was tuned to give 85 to 95°, capsize from about 45 to 50 %. Once inverted she stays so until a wave rolls her back.
- **Irregular sea:** Bretschneider, 18 components, ±23° spread. Heading 0° = head sea, 90° = beam from starboard, 180° = following.
- **Own breaking crests:** regular waves at the λ/7 limit break every time. Irregular: chance per encounter min(15 %, 2·(Hs/λp − 1/45) + 0.03·(wind over 30 kn)/30), height 0.6 to 1.1·Hs, at most λp/7.
- **Ocean:** Gerstner shader on a graded 300 × 300 grid out to 900 m. The wave components are shared with the physics; six wind-chop components are only visual.

### Known bug: righting arm above 50°
`gzDeg()` finds its row with `Math.floor(a / 10)`, but the table `SW.RM` has extra rows at 55° and 65°, so from 50° up it reads the wrong
rows. It returns 6 600 instead of 6 800 kg·m at 90°, peaks near 88° instead of 70° and the drawn curve is jagged. Fix: search for the row
instead, `let i = 0; while (i < T.length - 2 && a > T[i + 1][0]) i++;`. That changes knockdowns and capsizes, so afterwards check
the breaker tuning above again. `npm run check` reports this until it is fixed.

Runs made **with** the bug (20 runs of 10 minutes each), to be repeated after the fix:

| Case | Capsizes | Knockdowns |
|---|---|---|
| Gale on the beam: Hs 5 m, Tp 9 s, 40 kn, storm sails | 3/20 | 16/20 |
| Southern Ocean, running: Hs 9 m, 160° | 7/20 | not recorded |
| Southern Ocean, beam-on | 15/20 | not recorded |
| Hs 12 m, Tp 14 s, 60 kn, beam-on | 18/20 | not recorded |
| Hs 12 m, Tp 14 s, 60 kn, running at 5 kn | 0/20 | 2/20 |

## Blender cameras
`CAM` and `TGT` in Blender coordinates, `LENS` in mm, as environment variables. `WATER=0` puts her on the hard (concrete, keel blocks, stands).

| View | Settings |
|---|---|
| Port bow, afloat | `CAM=[-8.5,-19.5,5.2] TGT=[5.8,0,4.6] LENS=40` |
| Starboard quarter, afloat | `CAM=[15.2,4.6,3.6] TGT=[8.9,0.4,1.6] LENS=30` |
| Starboard quarter, on the hard | `WATER=0 CAM=[15,4.8,2.6] TGT=[8.4,0.3,0.4] LENS=26` |

The render script tunes materials by colour code and picks textures by number (t0, t1 hull sides, t2 transom, t4 teak): keep both in step with `index.html`.

## Engine model
`volvo-penta-2003t.html`, in millimetres: origin at the crank centreline on the front pulley face, x aft, y up, z to port. Overall size, crank
height, mounts and flange are from the Volvo Penta brochure drawing. Parts marked "est." were fitted by eye from photos, ±20 to 30 mm. Injection side is to port,
turbo and heat exchanger to starboard, gearbox MS2B 2.37:1. Part numbers follow the workshop manual (Michael has it).

## Known gaps
- Radome too big, solar panel a plain slab, outboard a box, teak slightly too orange, netting too bright.
- Transom name partly hidden by the rudder head.
- Not modelled: cleats, danbuoy, steering quadrant, autohelm, interior.
- Pins crowd in the cockpit: switch "Pin labels" off.
