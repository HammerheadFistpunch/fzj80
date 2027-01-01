# J80 front swivel and knuckle | Complete 07

Open the generated J80_Chassis_Complete_07.blend in Blender 4.5 LTS. Frame 71 shows the installed position, 1 right lock and 141 left lock. The rebuild also renders Swivel07.png in the output directory.

## Shape and alignment

The lower side of the polished swivel ball is more exposed on the reference truck. The previous wiper followed the 1° cambered spindle face and exposed slightly more of the upper side. The corrected casting transitions between two different machined faces.

- The inboard mouth carries a continuous felt ring and a drilled steel retainer. Its plane runs parallel to the line through the two trunnion race centers. Projecting the transverse axle direction onto the plane normal to that line gives the outward seal normal.
- The outboard flange retains 1° camber and 0.1° toe-in per side. Both bearings, the spindle, steering arm eyes and all rod centers retain their Complete 06 positions.
- The trunnion tables and journal registers terminate at the new land. The spherical surface extends 1 mm farther inboard. The stop bosses move 9 mm farther forward and aft to clear the retaining ring. Lock still comes from the linkage solve. Physical engagement of the stop bolts has not been calibrated.

The inclination is a geometric inference from the observed exposure, casting views and modeled pivot line. It is not a measured Toyota machining specification. The wiper land station, seal profile, boss positions and edge relief are estimates. The steering axis still has 3° installed caster and 13° front-view inclination. See [steering geometry and caster](STEERING_06.md) for sources and assumptions.

## Measurements on the saved model

| Check | LH | RH |
|---|---:|---:|
| Wiper plane inclination from vertical at center | 12.965° | 12.965° |
| Extra lower exposure along axle at center | 31.10 mm | 31.10 mm |
| Wiping band axial range from ball center | −63.94 to +23.62 mm | −63.94 to +23.62 mm |
| Steering frames checked | 141 | 141 |

Exposure is the difference between the uppermost and lowermost points at the middle of the wiping band, projected along the axle toward the wheel. It is not an arc length. The spherical track spans −65 to +44 mm. The mesh models an unloaded lip at a nominal radial offset of 0.04 mm. It does not simulate seal compression.

The [mesh checks](../source/screen.py) test the felt, retainer, screws and washers against the hardware on the same rigid knuckle at center. At every frame they check those parts and the shell against the stationary ball, neck and outer races. They also check the lip radius and track limits. No collisions were detected in these pairs.

The [tie rod path](../validation/tie_path_mm.csv) and [kinematic results](../validation/kinematics.csv) match Complete 06 byte for byte. There were no tie rod intersections with the two radius arm bodies over 1,692 sampled combinations. The deferred contacts with the pinion assembly, front stabilizer and locker cover remain listed in [screen.json](../validation/screen.json). These checks cover the digital assembly only.
