# J80 running gear and suspension architecture
**Engineering planning audit | 31 December 2026 | BeamNG.drive 0.41.0.0.332972 | Frame Rev 12**

## 1. Executive recommendation

Retain the game's established wheel, braking, powertrain, input and damper systems. Develop original J80-specific axle housings, geometry, arm structures, springs, dampers and sway bars around the Rev 12 frame. A vanilla D-Series suspension cannot simply be translated into the correct Toyota suspension. The Hopper is the strongest reference for discrete coils and shocks. Its crawler provides a useful later reference for bypass damping. The D-Series remains useful for drivetrain interfaces, six-lug wheel architecture and stable solid axle construction.

No frame or mod modifications were made. The local installation was readable without additional permission.

## 2. Actual installed parts and current mod configuration

Parsed 457 local and 6,849 vanilla part definitions across common, pickup, roamer, hopper, starlander, midtruck, utv, rockbouncer, atv and racetruck archives. This is a static inventory of these archives, not all vehicles in the game. Two files did not parse with the custom JBeam reader (J80 radiator and ATV 4x4 body); neither affects the suspension findings. The six J80 .pc files are GX, GXR, Imported, Standard, VX and VXR.

All six use the common D-Series shared components:

| Current part | Finding |
|---|---|
| pickup_4link | All six front suspensions. 28 declared nodes, 153 beam rows, excluding header. Separate lower links and an upper link rather than the Toyota leading-arm arrangement. |
| pickup_axle_R_4link | All six rear suspensions. 19 nodes and 83 beam rows. Different pickup link attachment geometry. |
| pickup_coilover_4link_F_lifted | All six front setups. 32.9 kN/m spring plus a damping and travel-limit beam each side, sharing the same endpoints. |
| pickup_coilover_R_lifted | Five rear setups. 26.32 kN/m spring, damper and limiter share endpoints. |
| pickup_coilover_R_offroad | GX only. Adjustable combined coilover; default spring 30 kN/m. |
| pickup_links_R_4link_offroad | All six rear link setups. |
| pickup_swaybar_F_SFA | No front sway bar selected in the six presets; the donor suspension exposes the slot with empty default. |
| pickup_swaybar_R | All six rears. |
| pickup_steering_4link | All six steering systems. |
| pickup_brake_F/R and pickup_hub_F/R_6 | All six use common pickup brake / hub interfaces. Wheels are predominantly original mod-specific parts with existing 16-inch tire slots. |
| pickup_differential_SFA, pickup_differential_R | Front open; five rear open, GX welded. Both axles use 3.55 final drives in all six presets. |
| pickup_transfer_case_4WD | All six; donor rangebox 1:1 or 2.2:1, locked center when engaged, disconnectable front output. |

The spring and shock forces are already separate in the numerical solver but share the same geometric attachment pair and the same selectable coilover part. The J80 needs independently positioned force paths and independent slots. The root frame defaults to a pickup IFS front and a pickup conventional rear axle; the presets override them. New defaults should also be corrected when integrating the new chassis.

## 3. Reuse matrix

Direct reuse means reference installed vanilla gameplay functionality or compatible mod parts; no vanilla mesh copies are required. Adapt means build original Toyota-specific parameters and interfaces around the native mechanism. Recreate means original meshes plus original JBeam geometry.

| Component | Classification | Best candidate / action |
|---|---|---|
| Frame and hardpoints | Retain | Rev 12 reference mesh, create a separate triangulated JBeam load path. Preserve body/engine/transmission attachment compatibility. CAD geometry alone does not define the physics. |
| Front axle housing | Recreate | New J80 housing, offset differential, knuckle/birfield shells, axle-side coil, damper, panhard, arm, steering and bump-stop pickups. D-Series solid axle and Hopper supply useful structural concepts. |
| Front leading/radius arms | Recreate | Pair of forged steel arms with two axle bushings and one compliant frame bush per arm. Represent axle pitch restraint and bushing compliance, avoid overconstraining solid axle articulation with rigid crossed braces. |
| Front panhard rod | Recreate | Single lateral load path, frame B, axle attachment on opposite side. Match arc to drag link. Determine actual lower mount and length from axle documentation/measurement. |
| Rear axle housing | Recreate | J80 housing, offset differential as appropriate to variant, axle-side upper/lower and panhard mounts, shock mounts, spring seats. |
| Rear suspension links | Recreate | Four independent upper/lower arms plus separate panhard; actual bush axes and lengths. Avoid using pickup donor link geometry or an artificial lateral lock. |
| Coil springs | Recreate + adapt | Hopper independent spring-slot concept; original spring mesh, upper/lower seat nodes, rate and free length; front/rear variants. |
| Shock absorbers | Recreate + adapt | Hopper independent damper slots and native bounded beam behavior; original cylinder/shaft/eye/stud visuals and real compressed/extended lengths. |
| Bump stops and droop limits | Adapt | Native support/bounded beams. Separate chassis stops from shock end stops so shock does not act as primary hard stop unless the actual hardware does. |
| Sway bars/links | Recreate + adapt | Native torsionbars with physical J80 pivot nodes and end links. Hopper and pickup demonstrate native torsionbar implementation; factory bar rates need measurement or calculation. Rev 12 brackets retain fixed bore geometry. |
| Steering | Recreate + adapt | Native steering hydros/torsionHydros, force feedback and power steering. Hopper and pickup have solid axle steering, but J80 steering box, pitman, drag link, tie rod and steering damper require actual geometry. Check bump steer across full travel. |
| Wheel hubs/spindles | Adapt | Keep standard six-lug wheel slot compatibility and connectedWheel device naming where possible. Rebuild Toyota hub geometry and kingpin axis, wheel bearings, spin axis, wheel node locations and offset. |
| Tires/wheels | Retain + adapt | Keep current custom 16-inch wheels/tires and compatible common tire options. Verify radius, width, track, rolling circumference and mass. Native pressureWheels remains appropriate. |
| Brakes | Adapt | Retain native pressureWheels, brakepad slots and brake/ABS systems; Toyota rotor/drum dimensions, brake torque, heat capacity and front/rear bias require calibration, plus rear drum variants where applicable. |
| Differentials, final drives, axleshafts | Adapt | Native differential/shaft devices and open/locking/LSD options. Build actual J80 4.11 and 3.71 final-drive variants, accurate inertia, friction, lock behavior and break thresholds. Keep device interfaces compatible with future ATRAC. |
| Transfer case | Adapt | Native rangeBox, differential and shaft devices. H1A part-time, HF2A full-time lockable and HF2AV viscous require distinct behavior, ratios and controls. Pickup's locked/disconnectable donor is only a starting reference for part-time operation. |
| Driveshafts | Adapt + recreate | Native shaft and torsionReactor devices, original Toyota shaft meshes and yoke locations, joint orientation, dynamic length/articulation and failure checks. |
| Powertrain mounts and crossmember | Recreate geometry / adapt | Reuse existing Toyota engine and transmission definitions where validated, mount them to Rev 12 support points. Keep drivetrain and frame load paths separate. |
| ABS/traction control | Adapt in later phase | Keep native wheel speed, pressureWheels braking interface, existing driver assistance as a separate integration task. Test actual wheel clamping and low-range behavior later. |

Other references: Starlander uses independent front torsion-bar and shock architecture, unsuitable for J80 axle kinematics. Medium-duty truck also has spring/shock separation but useful only as a high-load architecture reference. Hopper five-lug hub choices are not a dimensionally appropriate six-lug Toyota donor.

## 4. Hardpoint interface from Rev 12

Coordinates are in mm, X left positive, Y rearward, Z reference up. No assumption that existing JBeam and CAD use identical origins. Register coordinate systems against body mounts, wheelbase and hub centers before comparing positions. Values below belong to the frame model; axle and dynamic geometry must be determined separately.

| ID/component | X | Y | Z | Basis |
|---|---:|---:|---:|---|
| B front panhard frame point (model RH mirror of original datum) | -316 | -1831 | 193 | p351 |
| C/c front shock upper | ±448 | -1501 | 693 | p351 |
| E/e leading arm inner | ±362 | -855 | 105 | p351 |
| G/g rear lower arm inner | ±461 | 407 | 78 | p351 |
| I/i rear upper arm inner | ±221 | 828 | 232 | p351 |
| J rear panhard frame point | -576 | 1342 | 188 | p351 |
| Front spring seat nominal | ±488.1 | -1664.9 | 541.1 | Rev 12 spec, photo estimate, prior to final mesh shaping |
| Rear spring seat nominal | ±427.8 | 1158.1 | 473.1 | Rev 12 spec, photo estimate |
| Front sway link free wall hole | ±274.833 | -1320 | 228.410 | Rev 12 actual bore table, owner-confirmed retained station; 14 mm modeled bore |

The front sway link reference in the older photo-derived axes CSV is approximately ±299.3 mm across the cup. Use the confirmed bore through the free wall to establish the mounting surface and use measured hardware width to locate the link eye center. Extract the actual spring surfaces and rear shock upper mounting geometry from the finished blend (rear shock axis cant is owner-directed approximately 10–12 degrees). Do not infer actual spring free length, travel, mount offset or shock lengths solely from the reference mesh.

## 5. Native physics and existing donor values

For each wheel, use actual upper coil and lower coil seat nodes for spring force, separate upper and lower shock nodes for damper force, and chassis stop-to-axle nodes for the rubber bump stop. The spring supports sprung mass. The damper controls relative motion. Either can be represented between nodes without inserting physical mesh mass at every point; assign realistic component masses to the structural nodes, and independently render the moving parts with suitable flexbody grouping (or props for rigid subparts). A normal spring beam exerts force in tension as well as compression; if the coil can unseat during droop, model compression-only engagement and retention explicitly, instead of allowing it to pull the axle upward unrealistically.

A conventional passive shock can be a velocity-sensitive bounded beam, with zero normal beamSpring, using beamDamp for compression, beamDampRebound for extension, separate fast coefficients, and independent velocity splits where supported. Spring rate is N/m. Damp coefficients are N·s/m (sometimes documented N/m/s). High-speed damping refers to shock shaft speed, not vehicle speed. Use beamPrecompression or precompressionRange to establish the rest length; the latter gives a length change in metres at spawn. Gradual preload can reduce spawn transients. Damping cutoff and strength/deformation should be calibrated for the physics timestep and local node mass.

### Values actually found in current presets and Hopper

These are donor coefficients, not Toyota factory data. Values are per beam. LF/RF or LR/RR use equivalent coefficients.

| Part | k N/m | Slow comp | Fast comp | Slow rebound | Fast rebound | Split m/s |
|---|---:|---:|---:|---:|---:|---:|
| Current D-Series front lifted | 32900 | 3290 | 1750 | 7000 | 3500 | 0.20 |
| Current D-Series rear lifted | 26320 | 2068 | 1100 | 5000 | 2500 | 0.20 |
| Current D-Series rear offroad (default) | 30000 | 4000 | 9000 | 4000 | 4000 | 0.75 |
| Hopper stock front separate spring + shock | 31000 | 6000 | 3500 | 6000 | 4500 | 0.10 |
| Hopper stock rear separate spring + shock | 27000 | 5000 | 3000 | 5000 | 3800 | 0.10 |

The current lifted front and rear spring rest-length offsets are +150 and +270 mm, respectively. They are authored offsets relative to the original beam endpoints, not measured suspension lift. The additional limiter beam in each front/rear part has short/long ranges of 0.10/0.12 m and 0.10/0.18 m respectively. The GX rear offroad limiter has 0.04/0.35 m ranges by default. These are donor beam extents rather than wheel travel. All must be replaced or recalibrated for the actual J80. In Hopper, spring and damper endpoints differ; some limiting beams live inside spring or shock parts but use different structural node pairs. This is a useful separation pattern, though a native J80 bump-stop slot should be independent of the damper.

### Spring sizing and damping

Calculate wheel rate for each wheel and motion mode from geometry and measured sprung mass. For local motion ratio r = component length change / vertical wheel travel:

- Wheel spring rate approximately k_coil × r_spring².
- Wheel damping coefficient approximately c_shock × r_shock².
- Natural frequency approximately sqrt(k_wheel / m_sprung) / (2π).
- Critical wheel damping approximately 2 × sqrt(k_wheel × m_sprung).

For illustration only, 600 kg sprung corner mass at 1.25 Hz gives a wheel rate of about 37 kN/m. A coil motion ratio of 0.90 implies about 46 kN/m coil rate. A 0.85 shock motion ratio and 0.30 damping ratio imply about 3.9 kN·s/m shock damping near the linear operating point. These are calculation examples, not a proposed stock tune. Measure laden and unloaded axle/corner masses, unsprung mass, installed spring lengths, rates and shock curves. A solid axle has different effective motion ratios in symmetric bump versus cross-axle articulation; use full geometry rather than constant projection at large travel.

Use separate high-speed compression to tune sharp obstacle impact comfort and low-speed compression for body control. Strong enough rebound reduces oscillation, but excessive rebound can prevent the axle returning over repeated bumps (packing down). Test both. Derive each coefficient from the slope of a measured or desired force-versus-shaft-speed curve. Use a controlled damper dyno test in game to verify continuity and force direction near each velocity threshold. Bump stops should engage near actual contact and progressively stiffen from rubber compression; configure a suitable boundZone and limiting stiffness. Prevent coil bind, shock bottoming/top-out, rod overextension and mechanical interference.

### Advanced damping available now

The installed Lua controller vehicle/controller/bypassDampers.lua implements position-sensitive damping. It looks up named beams, evaluates displacement using current length relative to rest length, selects a travel zone, and calls the native setBoundedBeamDamp interface to change the directional and speed-dependent damping parameters. It runs within BeamNG's vehicle update flow. Hopper crawler fronts and rears actually use this controller; D-Series desert trucks, rockbouncer, UTV and racetruck also have implementations. This makes a separate long-travel bypass shock feasible without inventing a new physics system.

Recommend implementing this only as a later shock variant after a reliable passive setup. Define original shaft-position zones in metres around measured usable stroke, with softer central travel, increased compression approaching bottom-out and controlled rebound near full extension. Verify zone order, end clamping, damping continuity, no net energy input into a passive suspension, and behavior under extreme speed. The installed adaptiveDampers.lua actuator also changes bounded-beam damping for selectable modes; useful if later implementing a user-selectable electronic damper, unnecessary for stock J80.

## 6. Proposed original J80 slots

- Front axle assembly (standard housing and axle-side pivot network)
  - front leading arms (stock, caster correction, later drop brackets)
  - front panhard (stock/adjustable)
  - front coils (stock, heavy-load, lift, optional progressive/captured)
  - front shocks (OEM-type, heavy-duty, adjustable, long-travel bypass)
  - front bump stops
  - front sway bar (stock/heavy/disconnected test)
  - steering (J80 solid axle box/linkage; optional stabilizer)
  - front differential and final drive
  - hubs, brakes, wheel/tire interface
- Rear axle assembly
  - upper arms
  - lower arms
  - rear panhard
  - rear coils (same independent choices as front)
  - rear shocks (independent from springs)
  - rear bump stops
  - rear sway bar
  - rear differential, final drive, hubs, brakes, wheels/tires

Lift requires matching spring free length and rate, shock compressed/extended lengths, bump stop location, caster and panhard geometry, driveshaft articulation. A taller spring should not silently lengthen a shock. Preserve front/rear axle ratio pairing and exclude mismatched configurations. Use J80-specific names for new slots and nodes to avoid global conflicts with vanilla pickup.

## 7. Build and validation order

1. Freeze Rev 12 frame model. Register CAD and JBeam coordinate systems, map body, engine, transmission and suspension mounts. Record provenance (factory datum versus photo-derived versus proposed).
2. Obtain axle housing and hub dimensions, lower spring and shock centers, pivot locations, bushing diameters, knuckle/caster/kingpin dimensions, wheel center, axle mass and static ride height. Record steering box, pitman, drag link, tie rod and both panhard link dimensions and sway bar geometry. Need these before declaring stock geometry accurate.
3. Design axle housing and original links/knuckles as editable original geometry with calibrated node/beam load paths. Initial physics-only rolling chassis using stock tire/wheel interfaces and deliberately conservative springs/shocks.
4. Fit separate springs, shocks, and bump stops at the actual mounting points. Independently animate coil and shock assemblies; ensure no interference. Test pure bump, pure droop, articulation, both steering locks, axle torque reaction, shaft extension and link/bushing motion.
5. Tune stock height, corner loads, sprung/unsprung mass, heave/roll response and damping on flat ground. Check node masses, beam stress, timestep stability, console errors, and excessive stiffness/duplication. Confirm spring swaps change height/rate independently; shock swaps change transient behavior with negligible static height change.
6. Run repeatable tests: speed bump, ramp/RTI style articulation, washboard, side hill, braking, steering swept travel and low-speed obstacle. Record axle clearance, shock length/velocity, coil length, wheel forces, suspension travel, wheel loading, bump-steer, damage and settling time. Compare with a stock physical J80 when data is available.
7. Add factory and off-road variants, locking diffs, transfer cases, then advanced bypass/ATRAC integration. Test variants with normal loaded and expedition configurations before extending the range.

## 8. Source map and limits

Installed local source locations, checked in 0.41:

- content/vehicles/common.zip → vehicles/common/pickup/pickup_suspension_F_4link.jbeam, pickup_suspension_R_4link.jbeam, pickup_suspension_F_heavy.jbeam, pickup_suspension_R.jbeam, pickup_brakes.jbeam, pickup_hubs_F.jbeam, pickup_hubs_R.jbeam, pickup_differential_SFA.jbeam, pickup_differential_R.jbeam, pickup_transmission.jbeam
- content/vehicles/hopper.zip → vehicles/hopper/hopper_suspension_F.jbeam, hopper_suspension_R.jbeam and crawler/hopper_suspension_F_crawler.jbeam, crawler/hopper_suspension_R_crawler.jbeam
- content/vehicles/pickup.zip → vehicles/pickup/deserttruck/*suspension*.jbeam
- lua/vehicle/controller/bypassDampers.lua and controller/drivingDynamics/actuators/adaptiveDampers.lua
- Local J80 mod root ToyotaLandCruiserJ80HHFP/vehicles/cruiserj80, six .pc files, frame JBeam, wheels and tires.
- Frame Rev 12 deliverable: hardpoint CSV, accessory bore CSV, photo-derived axes CSV, precision model/specification.

Official references:
- [Beams](https://documentation.beamng.com/modding/vehicle/sections/beams/)
- [Bounded beams](https://documentation.beamng.com/modding/vehicle/sections/beams/bounded/)
- [Torsionbars](https://documentation.beamng.com/modding/vehicle/sections/torsionbars/)
- [Hydros](https://documentation.beamng.com/modding/vehicle/sections/hydros/)
- [Torsion hydros](https://documentation.beamng.com/modding/vehicle/sections/torsionhydros/)
- [Flexbodies](https://documentation.beamng.com/modding/vehicle/sections/flexbodies/)
- [Debug tools](https://documentation.beamng.com/modding/vehicle/intro_jbeam/debugtools/)

No game launch, mesh donor fit test, runtime simulation, damper dyno test, independent physical metrology or stress analysis has been performed. Candidate assessments are based on local JBeam structure, controller inspection and Rev 12 data. The next deliverable should be a dimension/provenance table and axle layout, before committing to suspension tuning.
