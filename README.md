# J80 chassis engineering reference

**Complete 16** wraps the front radius-arm brackets around both rails and closes the gussets below the rail floor. The pivot axes are unchanged. Bend radii and weld locations are estimated. See [mount contact checks](validation/radius16.json).

**Complete 15** revises the [transmission relief and V mount](docs/RELIEF_15.md).

**Complete 14** adds the [boxed crossmember and automatic mount](docs/CROSSMEMBER_14.md). The mount is ready for transmission fitment. The temporary transfer case cradle has been removed.

Complete 13 restores the [original HF2AV scan with filled boundaries](docs/SCAN_13.md) and keeps the [crossmember hardware](docs/CASE_12.md). The scan is a visual reference with some intersecting patch faces.

Complete 11 adds [the HF2AV transfer case, mount and telescoping driveshafts](docs/DRIVELINE_11.md). Installed spans are 853.36 mm front and 1031.16 mm rear. Both shafts have 127 mm total design travel.

Complete 10 adds a [Toyota-style steering box](docs/GEARBOX_10.md) with the input above the rail and inboard of the LH spring. It reshapes the front stabilizer arms over the tie rod and retains the changes to the [front and rear third members](docs/THIRD_MEMBER_08.md) and the steering rebuild with [inclined swivel openings and wipers](docs/SWIVEL_07.md). Read the [caster and steering notes](docs/STEERING_06.md) and [frame-by-frame tie rod coordinates](validation/tie_path_mm.csv). The [suspension audit](docs/KINEMATICS.md) describes Complete 05. The handoff describes Complete 01.

The tie rod clears both radius arm bodies in the sampled poses. The [third-member screen](validation/third_member_clearance_mm.csv) found a minimum modeled gap of 2.43 mm at the front casting. The front stabilizer now clears the tie rod across 1,692 sampled combinations. The minimum modeled cross-tube gap is 12.38 mm. See `validation/screen.json`.

## Start here

- [Handoff and decisions](docs/HANDOFF.md): completed work, assumptions, unresolved issues, and scope.
- [Build and test roadmap](docs/BUILD_AND_TEST.md): what to do next and how to translate into JBeam.
- [Source and reference map](docs/SOURCES.md): exact revision sequence, rebuild instructions and local inputs.
- [Current design points](data/current_design_points_mm.csv): 72 design-coordinate rows in mm, with provenance; not all directly measured from the mesh.
- [Current steering, arm and axle screen](validation/screen.json) and [motion results](validation/kinematics.csv)
- [Complete 01 measured model geometry](validation/current_mesh_measurements.json): independently extracted from the saved Blender file, not from a real truck.
- [Damper lengths](data/shock_lengths_mm.json): current combined front and rear measurements.
- [Complete 01 object inventory](validation/mesh_inventory.csv): names, collections, centroids and bounds.
- [Complete 01 preview](previews/Front.png).

## Primary editable asset

Build and open **source/final01/output/J80_Chassis_Complete_16.blend** using Blender 4.5 LTS (checked with 4.5.9). No linked external image files were found. The scene is a visual assembly, not a simulation-ready rig and not a fabrication-certified CAD model. Scrub frames 1 through 141 for right to left steering at ride height. Frame 71 is straight ahead. Avoid exporting every visual detail into JBeam.

The canonical coordinate frame is X positive toward vehicle left, Y increasing toward the rear, Z up. Blender is in metres; the engineering tables are in mm. Origin Y=0 is the F/f body-mount station, and Z=0 is Toyota's imaginary standard line, not the ground. Axle centerlines are Y=-1693.2 and +1156.8 mm, both Z=94 mm. Wheelbase = 2850 mm.

## Repository layout

| Folder | Purpose |
|---|---|
| models/ | Archived Complete 01 baseline. Use the generator for Complete 16 |
| checkpoints/ | One prior combined model required to reproduce the final stage |
| source/ | Selected procedural Blender generators, inspections and verification scripts |
| data/ | Current design points and shock lengths; prior tables clearly separated |
| validation/ | Saved output, measured angles and WMS, contact screening, mesh inventory |
| docs/ | Handoff, roadmap, source index and prior engineering audits |
| previews/ | Current PNG renders |

Do not overwrite the current design table from a historical table. When changing a joint or component, update design coordinates, mesh, JBeam mapping (once built) and test record in the same commit.

## Quick rebuild

From the repository folder on Windows, with Blender 4.5 and Python with NumPy and SciPy installed

    powershell -ExecutionPolicy Bypass -File .\rebuild-final.ps1

If Blender is elsewhere, add -Blender followed by the full executable path. The script uses the saved pre-final checkpoint and writes to ignored source/final01/output/. It does not overwrite the tracked model. Inspect the result before replacing the authoritative model. This is an incremental repro path, not a claim that all predecessors have been rebuilt from scratch.

The repository contains no copied BeamNG game archive, old mod, factory service manual, or third-party reference photos. Obtain local inputs separately and review their redistribution permissions before publishing.





