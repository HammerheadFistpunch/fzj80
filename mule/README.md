# J80 suspension test mule

## Run it

Use [HHFP_J80_Mule.zip](HHFP_J80_Mule.zip?raw=true) as a single mod in the BeamNG user folder under `mods`. Search the vehicle selector for **J80 Chassis Mule**. The engineering configuration is an unpowered, ballasted chassis with steering, wheel brakes and rear parking brakes. Use a slope or tow it to test motion. Load only one variant at a time. It has an independent vehicle ID, `hhfp_j80_mule`.

The public model has original six-spoke wheels and 265/75R16 tires. A local build can use the alloy from an existing J80 model. Both variants use the same zero-offset pressure wheels, 24 rays and 32 psi. These are the test wheel dimensions. The tread and carcass are generated here.

## Build on Windows

Use Blender 4.5 LTS with Collada export, Python 3.12 with NumPy and SciPy, and BeamNG.drive with the x64 console. From the repository root run the following in PowerShell.

```powershell
python -m pip install numpy scipy
.\mule\build.ps1
```

Optional arguments include `-Blender` for an executable path, `-Game` for the install directory, and `-LocalWheelSource` for an authorized local cruiserj80.dae containing cruiserj80_alloy. The local variant goes to `dist/HHFP_J80_Mule_local.zip`. Keep it out of the public tree. Use `-SkipPhysics` only for checking graphical exports without the game.

The build regenerates Complete 02 from the checkpoint, screens 42 poses, samples rail sections, builds the physics, exports 47 flexbodies and checks the ZIP. To iterate on [calibration.json](calibration.json) after the first build, run `python mule/build.py`, `python mule/test.py`, then `python mule/package.py`. Stop if any step fails. The last visual export controls the wheel variant. Rebuild the visuals when changing hardpoints.

## Mechanical model

- Add (0, 268.2, 311) mm to the design points and divide by 1000 for game coordinates. Both axles start at 405 mm height in model space. Wheelbase starts at 2850 mm and both wheel mounting surface spans at 1612.9 mm.
- The box-rail frame and the two solid axles support a front pair of radius arms, rear four-link and two panhards. Eighteen eyes have separate sleeve and host nodes with axial and radial compliance, progressive limits and torsional resistance. The front housing has internal bracing between the knuckle bearings and the saddles. None crosses a suspension pivot.
- The pitman arm drives the passenger knuckle through a drag link. A straight tie rod behind the axle connects the two steering arms. Separate torsion elements resist differential motion of the two levers of each sway bar.
- The front and rear springs use the project estimates of 162 and 145 lbf/in per coil. See the [front notes](../data/historical/front07/README.md) and [rear suspension history](../data/historical/). Free lengths differ by side. Each shock has zero central spring stiffness, separate low/high-speed compression and rebound damping, and a 10 mm end cushion. Rubber stops use independent progressive compression limits after 36 mm front or 104 mm rear of relative closure from the construction pose.
- The expanded model has 787 nodes and 3756 beams. The 403 authored nodes total 2103.3 kg before pressure wheels, including 696 kg distributed over 12 body mounts. Ballast substitutes for absent vehicle systems. Corner weights and center of gravity still need scale measurements.

## Regression results

BeamNG.drive 0.41.0.0, build 332972. The [test runner](test.py) stages copies of the generated physics in an isolated user folder and starts a new console for each 10-second run. The [measurements](../validation/mule_results.json) include five standard cases and six comparisons. All ran to completion, with 381 samples per run. The test harness and comparison modifications stay outside the ZIP.

| Measurement | Released setup | Comparison |
|---|---:|---:|
| Peak front kingpin angle difference in axle coordinates during diagonal lift | 0.48 deg | 9.52 deg without housing bracing |
| Peak diagonal wheel height difference with both bars active | 450.7 mm | 877.6 mm without bar torque |
| Shock motion after level drop, RMS over all corners | 15.09 mm | 81.72 mm without central damping |
| Maximum front travel beyond initial stop contact during drop | 17.26 mm | 84.16 mm with stop force disabled |
| Maximum eye center displacement during drop | 5.07 mm | 4.38 mm with 50% firmer rubber beams |
| Front left spring span at 4 seconds in settle test | 373.93 mm | 383.97 mm with 10% stiffer coils |

The diagonal test ramps vertical force to 6300 N per corner at the left front and right rear hubs while steering. The height metric is the absolute difference between front and rear left-minus-right hub heights along frame up. It combines both axles. The largest change of the eight monitored link spans in that test was 0.22 mm. Shock RMS uses displacements between 1 and 3 seconds relative to each shock's 4-second reading. The no-stop and no-bar runs are diagnostic controls only.

The standard tests use reference heights of 0.46 m for settling and diagonal lift, 0.65 m for level drop, and 0.61 m for landings at both signs of 4 degrees of initial roll. These heights refer to the reference node. The smallest sampled compression reserve was 9.35 mm at the right rear. The smallest extension reserve was 25.25 mm at the right front. The test checks both limits against [shock working lengths](../data/shock_lengths_mm.json), excluding mounting hardware.

At 4 seconds in the settle case, caster measured 4.22/4.19 degrees and pinion nose-up measured 3.80/2.33 degrees front/rear relative to horizontal. Relative to the frame, pinion angles were 2.96/3.17 degrees. Both start at 4 degrees in the design pose. The measured wheelbase was 2854.79 mm. The steering samples reached about 19 degrees inside right and 24 degrees inside left. These observations describe the current load and steering input. They are not factory lock or alignment specifications.

## Remaining checks

- Confirm ride height, axle weights, bushing torque curves, spring variants, stop gaps and shock dyno data on a stock vehicle. Pinion angles depend on suspension position and rake. Verify driveshaft working angles once the transfer case is located.
- Beam and triangle groups approximate hard surfaces. Self-collision is off. Check actual clearances at combined steer and articulation, especially tires, the drag link, spring seats, bump rubber and damper bodies. Full-lock clearance, brake performance, fatigue and crash deformation are unverified.
- Small Grid loaded the local-alloy graphics before the final internal bracing change. The final physics were tested in the console. Automated graphical shutdown crashed in the same Windows module at the same address with the stock D-Series control. The cause remains unresolved. The automated exit script is excluded from both mods.
