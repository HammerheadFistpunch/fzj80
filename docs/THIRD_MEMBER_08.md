# J80 differential housings | Complete 08

The revised front third member clears the existing straight tie rod across the 141 ride-height steering positions tested. **The tightest modeled gap is 2.43 mm at full left lock.** The front stabilizer still intersects the rod at frames 3 through 139.

## How to inspect the model

Open J80_Chassis_Complete_08.blend in Blender 4.5 LTS. Use frames 1, 71 and 141 for right lock, straight ahead and left lock. The isolated third-member views omit surrounding parts for visibility. In the full model, the tie rod crosses the narrow underside of the casting before the flare at the pinion seal.

## What changed

| Datum or feature | Front | Rear |
|---|---|---|
| Pinion arrangement | High, +50 mm | Low, −50 mm |
| Lateral pinion offset from carrier, positive to vehicle left | +34 mm | −34 mm |
| Pinion pitch, nose up | 4° | 4° |
| Projection along the pinion axis, from the carrier center plane to the flange face | 232 → 272 mm | 257 mm retained |
| Flange diameter | 108 mm retained | 108 mm retained |
| Locker | Seat and actuator shifted 14 mm toward axle | Folded guard with access opening and two mounting feet |

The high and low offsets are perpendicular to the sloped pinion axis in side view. The front face moved 40 mm along the axis, or about 39.90 mm rearward and 2.79 mm up. This puts the flare and flange behind the rod. The cast bearing tunnel has a narrower lower profile and bracing that tapers into the bell. The ring gear and bearings inside the carrier have not been modeled or checked for fit.

Both housings have curved shoulder plates and perimeter welds that follow the original tapered tube surfaces. The pressed center sections now recede beneath the mounting registers. The wheel ends, steering arms, rods, radius arms, springs, stabilizers and frame keep their previous geometry. A comparison against Complete 07 found identical transforms for all seven steering groups across 141 frames.

## Measured clearance in the saved assembly

| Tie rod to | Right lock | Center | Left lock | Minimum | Frame |
|---|---:|---:|---:|---:|---:|
| Casting and seal area | 3.25 | 4.93 | 2.43 | 2.43 | 141 |
| Companion flange and nut | 79.76 | 30.07 | 64.75 | 29.82 | 77 |
| Front locker actuator | 9.89 | 64.03 | 32.66 | 9.89 | 1 |

All gaps are in mm. The [clearance table](../validation/third_member_clearance_mm.csv) gives every position. The screen measures the distance from the actual cross-tube centerline to triangular surfaces in Blender and subtracts a 15 mm tube radius. Adaptive subdivision bounds the numerical search within 0.01 mm for the sampled poses. That tolerance describes the calculation only. The [mesh screen](../validation/screen.json) also checks for intersecting triangles. The separate tie rod versus radius arm screen found no contact in 1,692 sampled combinations.

## Confidence and next measurement

The 12 front and seven rear J80 photographs from January 1 informed rib directions, the exposed neck, relative flange placement, actuator location and rear cover. The rendered FJ40 scan and the FJ45 SolidWorks assembly reference image informed the construction style of the shoulder plates, seams and ribs. No 40-series dimensions, meshes, axle positions or steering pickups were transferred. The native FJ45 parts were not used for measurement. The seal profile uses a nominal 38 × 74 × 11 mm reference for [90311-38047](https://www.shopraddcruisers.ca/pinion-seal-38x74x11-90311-38047.html).

The 272 mm front projection, lower casting contour, actuator placement and rib shapes are fitted estimates. The inherited offsets and angles are also provisional. The most useful physical check is the distance **parallel to the pinion axis** between the housing-to-carrier gasket plane and the driveshaft mating face. The model predicts about **223 mm** at the front, using the gasket midpoint 49 mm from the carrier center plane. A measurement of the nearest gap between the tie rod and the underside of the casting at full left lock would directly check the second sensitive assumption. The sweep omits load, compliance, driveshaft articulation and steering positions between integer frames. It cannot establish running clearance on the truck.

## Reproduce

Run `powershell -ExecutionPolicy Bypass -File .\rebuild-final.ps1` from the extracted root on Windows with Blender 4.5, Python, NumPy and SciPy. The generator starts from the included pre-final checkpoint and writes the assembly to `source/final01/output`. The new geometry is in [differential.py](../source/final01/differential.py). The validation script reopens the saved model and fails on a new steering contact outside the deferred stabilizer pair.
