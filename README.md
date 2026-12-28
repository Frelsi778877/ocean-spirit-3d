# Ocean Spirit — Shearwater 39 3D model

An interactive Three.js model of **Ocean Spirit (SA32A)**, a Dudley Dix–designed Shearwater 39 masthead cutter built by Nebe Boatworks in Cape Town. It also includes a wave roll and capsize simulator based on the boat's published stability curve.

![Ocean Spirit, port bow](images/ocean-spirit-render.png)

## Run it

`index.html` is a single file. Open it in a browser; it loads three.js r128 from a CDN, so you need to be online. Add `#wave-sim` to the address to open straight into the simulator.

- **Views:** 3/4, starboard, port, bow, stern, plan, underbody. Drag to orbit, right-drag to pan, scroll to zoom.
- **Toggles:** water, rig, netting, canvas, wireframe.
- **Maintenance overlay:** exterior maintenance items pinned to where they are on the boat and coloured by status. The data is a snapshot from the owner's maintenance tracker.

Working on the model, with or without an AI assistant: start with [AGENTS.md](AGENTS.md).

## The boat

| | |
|---|---|
| LOD | 12.00 m |
| LWL | 10.30 m |
| Beam | 3.90 m |
| Draft | 1.80 m |
| Displacement | 9 800 kg |
| Ballast | 3 800 kg |
| Rig | Masthead cutter |

**Sources:**
- **Profile:** measured from the Dudley Dix sail plan (1:25), scaled to a hull length of 12.0 m.
- **Details and livery:** taken from photos of Ocean Spirit herself.
- **Hull shape:** sister ships were used for the hull sections. These are parametric, not from a lines plan.

## Wave roll simulator

![Survival storm](images/wave-sim-survival-storm.png)

**Stability data:** the Dudley Dix stability curve for the Shearwater 39, read off every 10° and checked against the published righting moments of 6 464 / 8 683 / 6 800 kg·m at 30 / 60 / 90°. From it: angle of vanishing stability ≈ 142°, GM ≈ 1.26 m, maximum righting lever ≈ 0.91 m at about 70°.

**Roll model:** single degree of freedom, nonlinear.

`I·φ̈ + damping + Δ·g·GZ(φ − 0.75α) = wind moment + breaking-wave impulse`

- α is the wave slope averaged over the hull.
- Wind heeling force falls off as cos² of the heel angle, and the sails add roll damping.
- Past about 80° the mast is in the water, which adds a lot of damping.
- Integrated with RK4 at 240 Hz.

**Sea:**
- Regular waves, or an irregular sea built from a Bretschneider spectrum.
- Encounter period takes boat speed and heading into account.
- Waves are capped at what can physically exist: H ≤ λ/7 for a regular wave, Hs ≤ λp/10 for an irregular sea.

**Breaking waves:** the user can send one, or they occur on their own in steep or stormy seas. The impulse is calibrated to published model-tank findings: a breaker of 30 % LOA knocks a yacht down, and one of about 55 % LOA capsizes most yachts.

**Graphics:** the ocean is a GPU Gerstner shader with Fresnel sky reflection, whitecaps, spindrift and spray. The sky clouds over as the wind rises.

Use it as a teaching model, not a safety certificate. Roll inertia, damping and how often waves break on their own are estimates.

![Breaking wave](images/wave-sim-breaker.png)

## Engine model

`volvo-penta-2003t.html` is a separate interactive model of the boat's engine, a Volvo Penta 2003T with an MS2B reverse gear. Open it in a browser the same way. Parts marked as estimated were not measured.

## Blender renders

`blender/ocean-spirit-render.py` rebuilds the scene from `ocean-spirit-scene.json` (a dump of the three.js meshes) and renders it in Cycles.

- **Run:** `blender -b -P ocean-spirit-render.py -- W H SAMPLES out.png`.
- **Camera:** set with the environment variables `CAM`, `TGT` and `LENS`.
- **Hard-stand:** `WATER=0` puts her on the hard-stand.

![On the hard](images/ocean-spirit-stern-hardstand.png)
