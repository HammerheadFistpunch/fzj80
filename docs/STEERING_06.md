# J80 front steering | Complete 06

The [Complete 07 swivel revision](SWIVEL_07.md) retains this linkage and replaces the seal and casting geometry. The current rebuild produces Complete 07.

Open the Blender file and scrub the timeline at integer frames. Frame 1 turns right, 71 is straight ahead and 141 turns left. The vehicle is at ride height. The suspension cases in the CSV are separate calculations.

## Where Toyota puts caster

The upper and lower bearing seats in the fixed axle ball define the pivot line relative to the housing. The upper cap and the lower steering arm carry the journals on that line. The knuckle rotates about it. Toyota adjusts bearing preload with the shim at the cap. The alignment procedure lists caster as nonadjustable.

The two axle bushings of each radius arm locate the housing in pitch as the arm swings about its frame bushing. Installed caster measures the pivot line from vertical in side view. Positive caster puts the top toward the rear. Both the bearing locations and housing pitch matter. A suspension lift can reduce caster without changing either bearing seat.

**Use 3° once, at stock ride height.** For the modeled 130 mm bearing spacing, the upper center is 6.630 mm aft and 29.206 mm inboard of the lower, with 126.503 mm vertical separation. The two projections give 3° caster and 13° steering axis inclination. Keep these seats fixed to the housing as the axle pitches. Avoid adding a second 3° at the arms.

The existing front radius arm bolt line falls 3.053 mm over 185.712 mm toward the rear. Its side-view normal leans 0.942° aft. The modeled pivot is another 2.058° aft of that normal. This split depends on the chosen datum and the modeled bushings. The manual provides the installed angle. The factory housing machining angle relative to the radius arm bolt line remains unverified.

| Modeled front axle movement | LH caster | RH caster | Pinion nose up |
|---|---:|---:|---:|
| 30 mm droop | 0.948° | 0.952° | 6.050° |
| Ride height | 3.000° | 3.000° | 4.000° |
| 36 mm bump | 5.462° | 5.460° | 1.539° |

These are results from the existing suspension fit. They describe the model, with bushing compliance approximated through residuals. No radius arm, stabilizer, pinion or mule edits were made.

## Geometry and evidence

Toyota's approximate installation lengths are held at **1,233 mm** across the rear tie rod and **1,090 mm** across the front relay rod, measured between ball centers. Wheel alignment uses +1° camber and 0.2° total toe-in. The nominal 1,612.9 mm wheel mounting face span is retained. The inside wheel reaches the upper end of Toyota's 32°–35° range. The other wheel reaches 31.173° against a 31° reference.

The knuckle photographs informed the hollow swivel, wiper and retainer, bearing tables, spindle flange, caliper ears, stop hardware, lower journal pad and rising forged arms. The RH lower arm carries both eyes. The LH arm carries the rear eye. Photographs establish shape and assembly relationships. The following fitted coordinates need measurements on an original axle. X is left, Y rearward and Z up in mm.

| Fitted point | X | Y | Z |
|---|---:|---:|---:|
| Swivel and modeled Birfield center | ±654.571 | −1693.2 | 94 |
| Rear tie rod ball | ±616.5 | −1478.2 | 102 |
| RH front relay ball | −653.418 | −1913.2 | 125 |
| Pitman ball | 425 | −2050 | 205 |
| Steering damper moving eye | 366.627 | −2090.595 | 200.670 |

The 74 mm swivel radius, bearing spacing, cast profiles, tapers and fasteners are estimates. The rear eye follows the study. The forward horn and pitman eye were refitted together to clear the assembled panhard bracket while holding the sector center and relay length. Each steering position solves both rod lengths with the two independent knuckle rotations. The steering damper telescopes between its fixed and moving eyes.

## What the sweep showed

| Frame | LH wheel | RH wheel | Midpoint X | Midpoint Y | Midpoint Z | LH ball Z | RH ball Z |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | −31.17° | −35° | 116.67 | −1516.42 | 103.77 | 129.43 | 78.11 |
| 71 | −0.10° | 0.10° | 0 | −1478.20 | 102.00 | 102.00 | 102.00 |
| 141 | 35° | 31.17° | −116.67 | −1516.42 | 103.77 | 78.11 | 129.43 |

The midpoint rises 1.77 mm and moves forward 38.22 mm at lock. Each eye follows its inclined pivot. The 51.31 mm difference in end heights tilts the rigid rod about 2.39°. Forcing pure lateral translation would separate the eyes from the steering arms.

- The maximum linkage closure error measured in Blender was 0.00684 mm across 141 frames. See [rod coordinates](../validation/tie_path_mm.csv).
- Neither forged radius arm body intersected any tie rod component across 141 steering positions and 12 suspension states. The screen rotates each arm from the fixed frame eye to the solved aft axle eye and compares meshes in axle coordinates. This approximates articulation and does not solve compliance or combined heave and roll.
- At ride height the tie rod intersects the front stabilizer in 137 frames, pinion or flange parts through part of the sweep, and the front differential locker cover hardware near right lock (frames 1–4). See the [contact list](../validation/screen.json). Keep these visible for the next packaging pass.
- A separate comparison against Complete 05 matched all 582 selected protected meshes by world-space vertices. A supplemental 11-position check found no further intersections in selected seal, steering arm, brake and damper pairs.
- The animation imposes steering targets. The physical stop bolts, sector travel (−53.36° to +42.79°), damper eye span (443.74–676.83 mm), tire clearance and CV internals need confirmation. No load, kickback, deflection or road-safety conclusions follow from this geometry.

## Rebuild

Use Blender 4.5 LTS and Python with NumPy and SciPy. From the extracted root run `powershell -ExecutionPolicy Bypass -File .\rebuild-final.ps1`. The script computes the poses, builds from the supplied checkpoint, reopens the result and runs the mesh checks. Output goes to `source/final01/output`. The checkpoint is the pre-final assembly. The earlier Complete 05 comparison was a separate verification.

## References

- Toyota RM510U, [front alignment and turning limits](https://jdmfsm.info/Auto/Japan/Toyota/Land%20Cruiser/J80%20Land%20Cruiser%2080%20%281990-1997%29/1997%20Land%20Cruiser%20Service%20Manual%20USDM%20%28RM510U%29/pdf/SA/FWA/INSP.pdf), [knuckle and bearing installation](https://jdmfsm.info/Auto/Japan/Toyota/Land%20Cruiser/J80%20Land%20Cruiser%2080%20%281990-1997%29/1997%20Land%20Cruiser%20Service%20Manual%20USDM%20%28RM510U%29/pdf/SA/SKAAS/INST.pdf) and [steering linkage installation](https://jdmfsm.info/Auto/Japan/Toyota/Land%20Cruiser/J80%20Land%20Cruiser%2080%20%281990-1997%29/1997%20Land%20Cruiser%20Service%20Manual%20USDM%20%28RM510U%29/pdf/SR/STELIN/INST.pdf).
- Metal Tech 4x4, [80 Series caster correction and radius arm mounting](https://www.metaltech4x4.com/blogs/blog/80-series-lancruiser-caster-correction-plates-vrs-drop-brackets).
- Local knuckle photographs and the preceding J80 steering study. Reference images are excluded from this package.
