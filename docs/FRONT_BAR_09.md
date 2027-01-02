# J80 Complete 09 | Front stabilizer

The bar rises from both axle eyes, passes above the tie rod, then drops to the original frame saddles. The new slope and bend are clearance fits. The direct attachment, 28 mm diameter, center dip, pinion, steering and suspension pickups are unchanged.

Open J80_Chassis_Complete_09.blend in Blender 4.5 LTS. Scrub frames 1–141 with 71 straight ahead. Suspension travel is simulated separately in the validation script.

| Steering and suspension case | Minimum cross-tube gap |
|---|---:|
| Straight at ride height | 37.38 mm |
| Steering sweep at ride height | 33.88 mm |
| All sampled combinations | 12.38 mm |

The screen combines 141 steering poses and 12 axle states, including independent bump, droop or roll. The closest approach was at frame 93 with 80 mm bump and zero roll. The numerical clearance is measured from the tube axis to the transformed bar and forged ends, less 15 mm tube radius. Separate triangle intersection tests include the other tie rod parts. These are rigid geometry checks. They omit compliance, simultaneous roll and bump, and steering positions between frames.

Run powershell -ExecutionPolicy Bypass -File .\rebuild-final.ps1 from the extracted folder with Blender 4.5, Python, NumPy and SciPy. Output goes to source/final01/output. The original Complete 08 third-member notes are historical. The bar contact mentioned there has been addressed.
