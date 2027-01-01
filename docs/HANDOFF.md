# Engineering handoff — 31 December 2026

## Objective and project boundary

Build a dimensionally defensible digital replica of the 80-series Land Cruiser underbody, and use it to drive a clean, efficient JBeam implementation. Start with the 1995–1997 US-market FZJ80, left-hand drive, stock ride height/geometry; preserve the owner's modified 40th Anniversary truck as a separate future configuration. Current physical observations of 6° caster and 6° rear axle angle include modifications. Do not silently treat them as stock.

This handoff covers the engineering chassis branch. The previous cleaned J80 mod, existing body/interior work, stock wheels/tires, powertrain choices and prior cabin Rev 36 are separate integration inputs. They were not altered or merged. See SOURCES.md for their local locations. The new chassis is not a functioning vehicle or real-world certified design.

## Completed baseline

| System | Current state |
|---|---|
| Frame | Rev 12, independently reconstructed rails/pressed sections, crossmembers, six body-mount pairs, steering and powertrain bracket interfaces, boxed coil/shock towers, front/rear link brackets and sway bar pickups. Front frame sway cups are 5/16 in (7.9375 mm), open below and welded to rail side/top with a single-shear hole. |
| Axles | Original front and rear housing reconstructions, variable pressed section rather than a constant round tube; 8.75 in front, 9.5 in rear ring gear clearance exterior shapes, removable third members and visual E-locker actuators. Front high pinion and rear low pinion. Ends contain hubs, brakes, knuckles and bearing/cap details. |
| Front links and steering | Stock-style curved forged radius arms, two axle eyes per side, lower revised axle cheeks, hardware, compact passenger panhard clevis and double-kink panhard, front straight pitman-to-passenger drag link, rear straight knuckle-to-knuckle tie rod. The last revision lowers rear knuckle arm seats and tie-rod ball centers 36 mm rather than bending the ends. Steering damper and steering-gear/pitman fit proxies. No actual runtime steering constraint. |
| Rear suspension | Four independent links with visual bushings, panhard, boxed frame hanger, revised axle panhard/sway saddle and opposite-side sway bracket. Coil seats and canted forward/outboard lower shock brackets. |
| Coils | Separate front and rear springs, installed geometry and free-length shape keys on both axles. Stock rates/lengths are community-source provisional variants rather than factory-validated measurements. |
| Shocks | Separate 38.1 mm nominal twin-tube models; front stem/stem, rear stem/eye; separate rod, housing, grommet/eye hardware and stroke properties. Rear upper standoff hardware removed; flush reinforcement. Stray exhaust hanger removed. Front arm frame hardware added. |
| Anti-roll bars | Original front and rear bar geometry and end links fitted to modeled existing mounts; front carrier sleeves/clamps; rear route clears shock boxes and differential in the static pose. Bar ODs chosen as 28 mm front and 25 mm rear, NOT measured or verified OEM sizes. |
| Latest angles | Front pinion nose-up 4° and rear pinion nose-up 4°; kingpin axes independently at 4° positive caster and 13° SAI. Wheel hub line retained. |

The current working model was saved after the last geometry pass, before final delivery was paused. It opens in Blender 4.5.9. It supersedes all previous assembled files. The immediately previous pre-sway-bar model is included for rollback and reproducibility.

## Key numbers

| Item | Value | Confidence/basis |
|---|---:|---|
| Wheelbase | 2850 mm | Factory reference; axle center design spacing |
| Wheel mounting surface span | 1612.9 mm / 63.5 in front and rear | Owner supplied; verified saved mesh |
| Front/rear hub center Y | -1693.2 / +1156.8 mm | Model placement; relative factory datum |
| Hub center Z | 94 mm | Assumed pose; not ground height |
| Pinion pitch, both | 4° nose-up | Midpoint of requested 3–5° stock estimate; saved mesh verifies |
| Caster | 4° | Target stock assumption, checked at modeled trunnion races |
| SAI | 13° | User-supplied factory value, checked at modeled bearing centers |
| Front tie rod rear ball center | X ±602, Y -1514.2, Z 75 mm | Inferred geometry; final pass lowers rear ends 36 mm |
| Front shocks | 353.06–601.98 mm, working length 536.15 mm | Reported stock lengths, modeling seat/shoulder convention |
| Rear shocks | 360.68–604.52 mm, working length 462.98 mm | Reported stock lengths, modeling seat/shoulder convention |

Refer to data/shock_lengths_mm.json for mount span separately from working length. Front static extension reserve is only ~65.8 mm under that convention; verify extension, bump stops and ride-height conventions before running extended travel.

## Validation and unresolved work

- Latest saved model measurement: both WMS 1612.9001 mm; front and rear pinion 4°; LH/RH caster within 0.001° of 4° and SAI within 0.001° of 13°. These verify geometry in the file, not Toyota tolerances.
- Final static BVH checks screen the new anti-roll bars and straight tie rod against other visible geometry. Expected contact remains at seated hardware, mounting tabs, sleeves and cushions; review full Contact.json rather than interpreting it as zero contacts. Targeted checks found no additional reported surface intersections between selected front steering/pinion, arm and damper pairs. This is a limited mesh intersection test, not minimum-gap or full swept-volume analysis.
- The bar route, shape and end-link angles are estimated. Check front cup shear orientation/carrier seating, rear shock clearance through travel, bracket lands and lateral bushing axis. Front actual sway-link eye X differs from the documented plate/bore X; these are different physical planes, not interchangeable pickup points.
- Radius arms were locally deformed to follow the new pitched axle bolting. Verify eye concentricity, rigid link axle-to-frame pivot distances and rubber compliance before deriving physics nodes. The final script updated coil shape-key geometry with the installed pose; check isolated free lengths against the original nominal values rather than assuming they remained identical. Steering seats need verification at lock. No static overall interference audit, stress analysis or motion simulation was completed after final changes.
- Stock factory frame alignment dimensions have strong provenance, but photos establish many shapes and relative positions rather than verified hole coordinates. The actual modeled LHD mounting locations may be shifted across bracket faces or longitudinally relative to the factory alignment diagram; B was mirrored for the LHD arrangement. Do not simply use reference-point XYZ as the center of an actual sleeve. Compare the factory CSV, current design table and actual mesh inventory.
- No physical bump/droop, articulation, steering travel, collision, wheel fitment, mass distribution, JBeam stress, runtime stability, FPS or game loading tests have been performed with this combined model.
- No engine/transmission/driveshafts, functional brakes/ABS, wheel/tire packages or weight ballast in the new chassis yet. E-locker imagery is not working differential logic. Verify tire fit and stock wheel dimensions independently.

## Engineering intent going forward

Keep the original Blender model as the geometry authority. Create a normalized joint/coordinate schema with stable part and joint IDs, per-point provenance and explicit design pose. The current design-point CSV is a bootstrap, not a final interface. Store frame points and axle-local points separately so pose, caster and suspension changes can be solved rather than applying visual offsets ad hoc. A rigid axle pose, wheel/kingpin axes and link lengths should be computed from that shared schema. Generate JBeam nodes, mesh transforms and collision geometry from those data as practical.

A BeamNG model is not one node per CAD vertex. Use economical structures that reflect mechanical load paths; mesh detail stays visual. Update geometry and simulation in tandem rather than letting JBeam become the geometry authority. Keep geometry revisions incremental and preserve a baseline regression test.
