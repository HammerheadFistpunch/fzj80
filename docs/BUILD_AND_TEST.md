# Build path: chassis to standalone rolling test vehicle

## Phase 1 — first actionable goal

Build a unique vehicle folder and part namespace, e.g. vehicles/j80_chassis_test and j80test_* part/slot/node names. No changes to the current installed J80 mod. Use the stock J80 wheels and tires from the prior mod as locally available inputs (with permission to reuse). If original assets cannot be redistributed, require a local import step rather than putting them in the public repo. Start with a non-powered chassis that can be spawned, towed or pushed on test ramps; add steering input and simple brakes as necessary. A lightweight temporary powertrain can follow if needed for powered tests.

The test should be independent of the old suspension: no pickup 3-link axles or combined coilovers hidden behind new meshes.

## Build milestones

| Order | Build task | Acceptance criteria |
|---:|---|---|
| 1 | Freeze/verify geometry, datum transform, hub faces, wheel radius/offset and body-mount locations. Verify full starter hardpoint table with actual sleeve axes and steering pivots. Set a target stock loaded pose rather than assuming reference Z is ground height. | 2850 mm wheelbase, 1612.9 mm WMS; nominal 4° caster and pinion, 13° SAI in straight-ahead design pose. Explicit local-to-game coordinate transform. |
| 2 | Set up isolated mod package, vehicle info/config, root frame node network, rails/crossmembers with calibrated node masses, stiffness, break/deform and sparse contact geometry. | Spawns unpowered without parser errors, exploding beams or duplicate node/slot names. Mesh alignment verified. |
| 3 | Rear solid axle plus wheel interface. Original four links and panhard, independent from springs/shocks. Use distinct pivots and correctly oriented compliant bushes. Front solid axle plus two radius arms, paired axle-side eyes and chassis pivot per arm. | Each axle locates correctly. Opposite-wheel articulation is possible without overconstraint; correct pitch and yaw response. |
| 4 | Front steering kingpin pivot network at 13° SAI and 4° caster, actual pitman axis, drag link and knuckle-to-knuckle tie rod, steering damper. | Both wheels steer, no unwanted free degrees of freedom. Sweep both locks and check bump steer, geometry interference and rod/hub clearance. |
| 5 | Independent coil parts with spring rates and free lengths; separate dampers with compression/rebound and slow/fast behavior; separate bump stops/limit constraints. | Loaded height and wheel loads plausible; shock change does not effectively change static spring rate/height. Spring or shock can be swapped independently. No coil bind, bottom-out or shaft overextension. |
| 6 | Independent front/rear sway-bar parts and end-link motion. Calibrate effective roll stiffness and end-link/bush compliance. | Pure heave minimally affects bar; cross-axle displacement generates appropriate torsional resistance. Disconnect options useful for A/B tests. |
| 7 | Physical mesh export: original named parts, efficient triangulation, game-ready materials, separate moving components/groups, LOD strategy. Assign flexbodies/props to their own appropriate node groups. | Wheels/knuckles/axles/links/shocks move with their constraints, no stuck/floating/mis-bound meshes; compare baseline frame times and physics stability. |
| 8 | Temporary chassis ballast at plausible fore/aft heights to represent body, engine and payload. Test bare and ballasted chassis; log mass and balance. | Stable spawn and useful stock ride-height simulation, not a falsely topped-out unloaded frame. |
| 9 | Package and test in BeamNG. Tag baseline; only then merge approved separate body/cabin and drivetrain work. | Clean reload, no errors, stable behavior, repeatable regression report. |

## What to reuse versus author

| Reuse/reference | Recreate or configure specifically |
|---|---|
| Existing mod's authorized wheel/tire mesh, pressure-wheel definitions and suitable hub/brake/powertrain interfaces | J80 axle/hub hardpoints, offsets, mass, axle skeletons, differential layout, correct stock tire size and measured wheel dimensions |
| Vanilla steering box/pitman flexbodies if they fit; previous native_fit.json gives provisional transforms | Original steering linkage/hub pivots, steering geometry and actuator relationships; remove visual proxies after integration |
| Vanilla independent spring/damper/bump-stop examples, particularly Hopper, and existing bounded beam/controller mechanisms | Original independent coil and shock slots, endpoints, motion ratios, limits and J80-specific spring/damper tunes |
| Game input, wheels, brake and drivetrain infrastructure | Original frame node structure, radius arm and rear four-link/panhard topology, sway bar behavior, separate configurable differential modules |
| Vanilla position-sensitive bypass-damping pattern, later | Stock passive dampers first; advanced bypass/position-dependent variants only once baseline passes |
| Previous mod body/cabin where authorized | Registration to corrected 2850 mm wheelbase, local shell fit, rubber mounts, later Toyota powertrain/exterior/interior configurations |

The earlier engineering audit describes the original donor wheels as labelled 16x7 with 265/75R16 tires; the 1997 literature baseline is 16x8 / 275/70R16. Check actual wheel metadata and requested donor configuration, preserve the user's intended stock-looking test wheels/tires, and document any discrepancy. WMS is not tread width.

## Geometry to JBeam contract

1. Introduce a canonical JSON schema for datum frame, axle-local points, joint type/axis, stable IDs, material/mass properties, source and uncertainty. Import the current CSV as provisional input.
2. Generate structural nodes and beams from mechanical load paths. Pair left/right components, use rigid triangulation where appropriate but purposeful compliance at bushings. Avoid copying every mesh vertex into physics; avoid redundant constraints/duplicate overlapping nodes with contradictory beam properties.
3. Define separate flexible or rigid visual groups for component motion: frame, front/rear housings, both knuckles, arms, links, gear, shafts, springs, each shock body/rod, sway bars, hubs and brake assemblies. Keep internal visual-only detail off physics and simplify collisions.
4. Validate the model-to-JBeam coordinate transform, export in metres and test a known wheel face/center and body bolt pair. Keep JBeam node IDs stable as visuals improve.
5. Treat stock, modified (Man-A-Fre drop brackets, panhard relocation), lift springs/shocks and options as separate parameter sets, not modifications baked into canonical stock geometry.

For a spring, use actual component deflection and rate, preload and motion ratio. For dampers, use measured force-versus-velocity slopes or documented provisional tune, separately compression/rebound and high/low speed. Keep spring and damper physics distinct even when sharing a mount. Tune for vehicle sprung/unsprung mass, not unloaded mesh pose. See docs/historical/J80_Running_Gear_Reuse_Audit.md for the previous version-specific JBeam library/controller analysis. Verify against the locally installed BeamNG build before implementing; the earlier audit used 0.41.0.0.332972.

## Repeatable test suite

- Spawn/reload 10 times, settle from identical placement, compare node population, total mass, axle/wheel load, wheelbase, caster and ride height. Record warning/error counts and unstable beam groups.
- Static mesh checks: frame-to-axle, coil/shock seats, steering linkage, wheels-to-knuckles/arms/frame, pinion/differential, rear sway and shock boxes; check the full steering lock range.
- Kinematic sweep: equal front/rear bump/droop, one-wheel and cross-axle articulation, combined steering lock and bump. Track shock lengths and bounds, spring compression/free length and coil bind, pinion/driveshaft angles, steering alignment, tire clearance, bushing/link travel.
- Calibrate weight then springs, damping, bump stops and anti-roll bars in that order. Use ramps, speed bumps, washboard, brake tests and side slope. Record extension/compression reserve and minimum clearances.
- Compare anti-roll connected/disconnected, spring A/B and shock A/B; demonstrate independent tuning. Look for high-frequency chatter/oscillation, clipping, frame distortion and unintended motion.
- Performance: compare frame time and physics step/CPU behavior to vanilla and the current J80 mod under identical map, camera and vehicle-count conditions. Profile visual mesh and physics separately. Do not optimize on polygon count alone.
- Save each test configuration, installed game build, log, measured data and screenshot. A pass requires repeatable results, not just one good visual frame.

## Later (not first test scope)

Body/cabin fit (including prior facelift work), full drivetrain and driveshafts, factory engine/transmission/transfer-case choices, open/locker/LSD variants, ABS/braking, ATRAC low-range behavior, chassis/body collision/crash tuning and factory/modeled aftermarket variants. Keep realistic stock behavior as the reference configuration. Do not mix gears or driveline configurations with incompatible axle ratios.
