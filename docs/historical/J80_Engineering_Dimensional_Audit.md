# J80 dimensional engineering audit

**Phase 0 — evidence and engineering baseline | 30 December 2026**

## Executive decision

Retain and locally reshape the existing 80-series exterior artwork. Re-engineer the chassis skeleton and suspension as a coordinated system rather than rescaling the entire vehicle or continuing interior fit work prematurely.

The supplied 1995–1997 frame-alignment drawing provides an excellent frame-coordinate reference. The existing mesh has broadly plausible exterior proportions, but its nominal wheelbase is 100 mm too long. Its JBeam running gear is not actually a Toyota radius-arm/four-link system. Correcting the shell alone would not correct its handling, articulation, steering, drivetrain layout or crash response.

No original mod files have been changed. This is a static, source-coordinate audit, not an in-game validation.

## 1. Sources and method

- Supplied **1990-2003_LAND_CRUISER.pdf**, PDF pages 2–11 (printed pp. 342–351). Pages 2–3 cover 1991–1994; pages 4–11 cover 1995–1997. Pages 12–31 describe 1998-on vehicles and were excluded from the J80 baseline.
- Local standalone source: S:\GPT\ToyotaLandCruiserJ80HHFP\vehicles\cruiserj80.
- Static exterior mesh bounds: world-space COLLADA POSITION vertices transformed through the visual-scene matrices; source units metres, Z-up. Measurements exclude optional accessories and use selected stock shell/bumper meshes.
- Frame/body node and attachment geometry: cruiserj80_frame.jbeam, cruiserj80_body.jbeam, local configuration files and the exact installed BeamNG common.zip pickup suspension/hub parts. Coordinates below are nominal source positions, not loaded equilibrium positions.
- 1997 Land Cruiser owner's manual, p. 195 (PDF reader p. 152): 4,820 mm length, 1,930 mm width, 1,870 mm unladen height, 2,850 mm wheelbase, front/rear tread 1,595/1,600 mm. https://www.carmanualsonline.info/toyota-land-cruiser-1997-owners-manual/?srch=wheelbase
- 1997 Toyota brochure: geometry, 8-inch wheels and 275/70R16 stock tire; full-floating rear axle, four-link coil rear, recirculating-ball steering. https://xr793.com/wp-content/uploads/2024/12/1997-Toyota-Land-Cruiser.pdf
- 1997 Toyota Product Source specifications: curb weights 4,751/4,850 lb depending on seating, 25.1 US gal fuel. https://xr793.com/wp-content/uploads/2025/12/1997-Toyota-Land-Cruiser-Product-Source.pdf

The selected reference is the 1995–1997 US-market FZJ80. Other factory trims and early production will need their own checks where dimensions or hardware differ.

## 2. Exterior dimensional baseline

| Dimension | Toyota | Mod source | Difference / interpretation |
|---|---:|---:|---|
| Wheelbase | 2,850 mm | 2,950 mm | +100 mm (+3.51%); donor wheel stations Y=-1,463 and +1,487 mm |
| Overall length | 4,820 mm | 4,908.5 mm | +88.5 mm (+1.84%); selected stock bumper extremes Y=-2,312.0/+2,596.5 mm |
| Overall width | 1,930 mm | 1,946.0 mm | +16 mm (+0.83%); front bumper envelope, excluding mirrors |
| Unladen height | 1,870 mm | Not verified | Raw body roof top Z=1,843.3 mm is not ground-relative ride height |
| Front/rear tread | 1,595 / 1,600 mm | Not verified | Wheel offsets, node offsets, wheel definitions and suspension settle must be resolved together |
| Nominal stock wheel/tire | 16x8; 275/70R16 | VX wheels labelled 16x7; 265/75R16 off-road tires | Establish a true stock test configuration first |

Raw source mesh bounds (mm):

| Mesh | X span | Y span | Z span |
|---|---:|---:|---:|
| cruiserj80_body (shell only) | 1,911.7 | 3,476.2 | 1,502.7 |
| cruiserj80_frame (incl. brackets) | 1,407.0 | 4,614.0 | 355.6 |
| cruiserj80_hood | 1,600.7 | 1,265.1 | 404.1 |
| cruiserj80_windshield | 1,546.5 | 534.7 | 490.8 |
| cruiserj80_door_FL | 276.7 | 1,104.6 | 771.3 |
| cruiserj80_door_RL | 281.0 | 943.0 | 1,259.1 |
| cruiserj80_bumper_F | 1,946.0 | 477.5 | 280.7 |
| cruiserj80_bumper_R | 1,813.8 | 719.7 | 268.5 |

These are mesh bounding boxes, not like-for-like factory opening-hole measurements. The shell is close enough that a blanket scale will likely do more harm than good. Correct wheel-arch spacing and overhangs with localized deformations, then verify body mounting and opening geometry. An illustrative axle-only correction retaining the present midpoint moves each axle inward 50 mm (new Y=-1,413/+1,437 mm). That is not a chosen final registration because wheel-arch centers and the frame datum must be fit together.

## 3. Factory frame layout: geometric datum

Use the 1995–1997 **2D frame drawing, printed p. 351**, with 3D distances on p. 350 as independent checks. Origin: the F/f body-mount longitudinal station, X=vehicle centerline; Z is relative to the drawing's imaginary standard line. BeamNG convention used here is X positive left, Y increasing rearward, Z up. Capital letters are Toyota right-side points; lowercase are left.

| Point | Function | Longitudinal Y (mm) | Half width from center (mm) | Datum Z (mm) |
|---|---|---:|---:|---:|
| A/a | Front body mount pair | -2,237 | 426 | 357 |
| B | Front lateral-control-rod frame point, RH | -1,831 | 316 | 193 |
| C/c | Front shock mounting pair | -1,501 | 448 | 693 |
| D/d | Body mount pair | -1,015 | 554 | 285 |
| E/e | Front leading-arm frame pivots | -855 | 362 | 105 |
| F/f | Body mount pair; longitudinal zero | 0 | 575 | 294 |
| G/g | Rear lower control-arm inner pivots | 407 | 461 | 78 |
| H/h | Body mount pair | 585 | 628 | 291 |
| I/i | Rear upper control-arm inner pivots | 828 | 221 | 232 |
| J | Rear lateral-control-rod frame point, RH | 1,342 | 576 | 188 |
| K/k | Body mount pair | 1,380 | 460 | 435 |
| L/l | Rear body mount pair | 2,015 | 635 | 359 |

The drawing's I/i half dimension is rounded to 221 mm; the p. 350 diagonal/3D diagram lists 443 mm between the two. Preserve the dimension precision instead of forcing an artificial sub-millimetre result.

A-to-L body mounts span 4,252 mm longitudinally. Body mounts total six pairs. The frame grows from narrow front rails to wider rear rails via a graduated flare between the leading-arm region and F/H stations; it has a forward and rear kick-up and a relatively low intermediate section. The mounting points do **not** define every outer rail face or bracket contour. A new visual mesh must still use the drawing profile and real photos/measurements for rail section and bracket thickness.

The early frame (p. 343) shares A-to-central and rear mount station separations and several transverse spans; some pickup widths differ (leading arm 730 vs 724 mm, rear lower arm 930 vs 922 mm, upper arm 450 vs 443 mm). Its imaginary Z datum is approximately 200 mm different, so do not interpret this as a true 200 mm lift. Keep early/late pickup variations as explicit data until verified.

## 4. Existing frame and body physics

The frame rails are represented by two vertically separated node lines (front centerline span 880 mm, middle/rear 1,100 mm). The longitudinal rail node extrema are -2,080 and +2,348.1 mm, a 4,428.1 mm span. The visible frame is longer (4,614 mm) and wider (1,407 mm including brackets). Those are different geometric quantities and neither is a directly measured Toyota rail envelope.

The existing body-frame beams have six bilateral break-group sets (AR/AL through FR/FL), but they attach to convenient shell floor and frame rail nodes through multiple long triangulating beams. They are not explicit Toyota bolt centers or localized rubber body mounts. Replace those with dedicated coincident/vertically separated mounting nodes at the six reference pairs, then distribute forces into appropriate crossmembers and body structures. Preserve breakaway behavior and test compliance; do not make the frame/body rigidly welded.

**Recommended scope:** new frame JBeam structure, new/edited visible rails and bracket mesh based on the measured datum, correctly separated mount nodes and crossmembers. Preserve existing stable section names only where meaningful for compatibility; avoid inheriting unrelated pickup frame geometry.

## 5. Suspension and steering — high priority

The base frame defaults are pickup IFS and a generic rear axle, while all six shipped configurations select pickup_4link and pickup_axle_R_4link. Those installed BeamNG parts are explicitly described as 3-link solid/live axle suspensions despite the legacy part IDs.

| Feature | Toyota reference | Existing donor source | Impact |
|---|---|---|---|
| Front locating geometry | Two leading/radius arms with frame pivots ±362 mm; panhard | Two lower links at ±516 mm, one upper link | Lower frame pivots 154 mm per side farther out; different axle rotation under travel |
| Front shock mount lateral location | ±448 mm | Frame defines ±473 mm, donor part defines the same IDs at ±530 mm | +25 or +82 mm per side; duplicate IDs must be eliminated or checked at runtime |
| Rear lower arm frame pivots | ±461 mm | VX uses off-road rear links, ±520 mm | +59 mm per side, before other offsets |
| Rear upper control arms | Pair at approximately ±221 mm | One upper link (rx2r at -230 mm) | Incorrect link topology, not a mere coordinate adjustment |
| Panhard mounting orientation | Drawing B and J RH | Donor front fx1l and rear rx2l are LH | Confirm LHD/RHD variations; current donor does not match this drawing |
| Axle housings | Toyota-specific axles and differential offset | Pickup front axle differential model/data, centered rear donor housing | Use correct Toyota axle/differential orientation and measured pinion locations |
| Spring/shock system | Separate coil springs and dampers, factory ride height | Donor pickup coilover parts; VX explicitly lifted | Redesign spring and damper geometry separately; build a stock reference config |

**Reasonable rebuild:** create unique J80 front/rear axle modules retaining compatible pressure-wheel and powertrain interfaces where possible. Reconstruct the front pair of radius arms, rear four links plus rear panhard, separate coil/shock mounts, steering box/pitman arm/drag link/tie rod, bump stops and sway bars. The frame-side hardpoints are known. Axle-side bushing centers, dimensions and stiffness, steering pivots, spring seats, damper travel and bump-stop contact surfaces need additional measurements or service illustrations. Derive correct ride height and roll centers by testing suspension travel, steering lock, wheelbase at compression/droop and cross-axle articulation in BeamNG.

## 6. Body opening constraint set

The supplied measurements are useful even without an exterior CAD model.

- Engine compartment / windshield (p. 344): front fender installation diagonal A–b 1,674 mm; matching fender-installation span A–a 1,439 mm; same-side A–B 824 mm; radiator mount spans D–d 768 and E–e 784 mm. Windshield/cowl assembly points F–f 1,444, G–g 1,236, F–g 1,448, f–g 554 mm.
- Front opening (pp. 345–346): cross-vehicle widths J/j 1,351; K/k 1,484; L/l 1,482; M/m 1,490; N/n 1,508; O/o 1,355; P/p 1,253 mm. Diagonals J–m 1,743; J–o 1,493; K–n 1,720; L–p 1,874 mm.
- Rear opening (p. 347): S/s 1,468; T/t 1,498; U/u 1,516; V/v 1,526; W/w 1,445; X/x 1,343; Y/y 1,246 mm. Cross-diagonals S–v 1,686; S–x 1,602; T–y 1,788 mm.
- Lift-up rear opening (p. 348): upper hinges 826 apart; stoppers 1,490 apart; lower hinges 930 apart; same-side upper/lower distance 1,140; cross-diagonal 1,438 mm.
- Swing rear opening (p. 349): same 826 and 1,490 mm upper/side constraints, plus 1,488 mm lower hinge span and other diagonals.
 
Use these assembly marks as a matching landmark rig in Blender. Fit landmarks and evaluate residuals, then move connected shell, doors, glass, fenders, hood, gate and trim consistently. A mesh bounding box is not a substitute for these measured locations. Do not infer precise exterior panel curves solely from hole data.

## 7. Component packaging

- **Engine bay**: preserve the Toyota engine choices and engine-control work. Recheck actual engine envelope, engine mounts, sump/axle clearance, radiator, fan shroud, intake and exhaust after the new axle/frame is fixed. Establish 1FZ-FE as the first reference and use its packaging interfaces for the early and diesel variants.
- **Transmission and case**: the H151F part currently uses a Gavril V8 transmission flexbody, and full-time case code uses pickup_transfer_case. The ratios/control logic can be retained where correct, but visual meshes, mount locations, case output coordinates and driveshaft geometry require Toyota-specific packaging. Confirm A442/H151 and H1A/HF2A/HF2AV separately.
- **Driveshafts and axles**: design around correct output/pinion locations, yoke positions, joint angles and sliding length at full compression/droop. Do not merely shorten donor driveshafts by 100 mm. Keep differential and locker options and ratios already defined, but wire them to the new axles.
- **Fuel tank/exhaust**: the long-range tank and diesel tank presently share a simplified local node cluster. Repackage OEM tank, long-range tank, shields, muffler and exhaust routing around the actual chassis and axle travel. The 1997 stock tank is 25.1 US gal (approximately 95 L).
- **Cabin**: preserve the existing work, including the separate facelift development revisions. Use shell/firewall/floor/tunnel/door constraints to relocate the finished interior as a group. Revisit exact dashboard, seat, column and console fit only after the shell and foundation are aligned.
- **Mass**: do not tune crash or handling to a visually scaled mesh. Resolve sprung/unsprung weights, frame/body stiffness, bushing compliance, driveline mass, fuel/occupants. For late USDM standard configuration, brochure curb mass is approximately 2,155 kg (5-seat) or 2,200 kg (7-seat); compare against a defined configuration, not VX off-road or engine swaps.

## 8. Implementation sequence and gates

| Stage | Work | Gate |
|---|---|---|
| 1 | Create datum / landmark rig; inspect wheel-arch center spacing, pick a body-frame registration, establish stock envelope | Wheelbase design target 2,850 mm; independent 3D distance checks; shell shape not yet modified |
| 2 | Build corrected frame visual mesh and JBeam with body mount node pairs, suspension brackets, crossmembers and crush structure | Frame mount pair coordinates within 5 mm of drawing as a project modeling target; correct node groups and no invalid/duplicate references |
| 3 | Build front and rear J80 suspension assemblies and steering | Stock tread, height, axle center; free steering and full compression/droop; no tire, sump, rod or driveshaft interference |
| 4 | Correct shell length/arches and opening landmarks locally; refit connected panels and collision nodes | Overall width/length within 10 mm modeling targets; openings within 5–10 mm where identifiable; doors/glass operate |
| 5 | Repackage engine, gearbox, case, shafts, exhaust, tank, wiring and accessory mounts; restore variants | Stock configuration and major swap configurations spawn; no physics instability |
| 6 | Restore interiors/trim and conduct dynamic tests | Mass, ride, steering, articulation, braking, damage behavior, geometry around all body mounts |

The 5 mm/10 mm limits are proposed virtual-model tolerances, not Toyota service tolerances. Do not claim achieved accuracy before measuring the actual configuration in BeamNG.

## 9. Limitations and decision requested

The PDF is a collision-reference dimension drawing, not a full engineering CAD package: it does not provide every rail face, body mount rubber thickness, suspension axle-side point, steering axis, engine/gearbox mount or static ride height datum. The 2D frame points can be built accurately relative to one another; absolute registration to the existing model requires additional landmarks. Runtime measurements, stock tire selection, trim/market, and loaded ride height remain to be verified.

Start with a reversible **chassis datum and frame prototype**, not the interior. Keep the current files untouched as the comparison baseline, preserve all previous work, and validate a stock late J80 before applying the same foundation to other configurations.
