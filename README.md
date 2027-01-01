# J80 chassis engineering reference

**Complete 02** is the current geometry trial. See the [kinematics audit](docs/KINEMATICS.md) for design changes, known limits and verification. Use the rebuild below to produce the updated assembly from the pinned checkpoint. The handoff documents describe Complete 01.

## BeamNG rolling chassis

Download [HHFP_J80_Mule.zip](mule/HHFP_J80_Mule.zip?raw=true) from this branch. Put the ZIP in your BeamNG user folder under `mods` and select **HHFP J80 Chassis Mule**. This is an unpowered test chassis with steering and brakes. Use a slope or a tow vehicle.

See [setup, test results and limitations](mule/README.md) and the [per-corner measurements](validation/mule_results.json). The generator uses the Complete 02 geometry. The older roadmap below is retained for context.

## Start here

- [Handoff and decisions](docs/HANDOFF.md): completed work, assumptions, unresolved issues, and scope.
- [Build and test roadmap](docs/BUILD_AND_TEST.md): what to do next and how to translate into JBeam.
- [Source and reference map](docs/SOURCES.md): exact revision sequence, rebuild instructions and local inputs.
- [Current design points](data/current_design_points_mm.csv): 74 design-coordinate rows in mm, with provenance; not all directly measured from the mesh.
- [Current steering, arm and axle screen](validation/screen.json) and [motion results](validation/kinematics.csv)
- [Complete 01 measured model geometry](validation/current_mesh_measurements.json): independently extracted from the saved Blender file, not from a real truck.
- [Damper lengths](data/shock_lengths_mm.json): current combined front and rear measurements.
- [Complete 01 object inventory](validation/mesh_inventory.csv): names, collections, centroids and bounds.
- [Complete 01 preview](previews/Front.png).

## Primary editable asset

Build and open **source/final01/output/J80_Chassis_Complete_02.blend** using Blender 4.5 LTS (checked with 4.5.9). No linked external image files were found. The scene is a visual assembly, not a simulation-ready rig and not a fabrication-certified CAD model. The assembly has 1,582 mesh objects, including two hidden mesh objects. Avoid exporting every visual detail into JBeam.

The canonical coordinate frame is X positive toward vehicle left, Y increasing toward the rear, Z up. Blender is in metres; the engineering tables are in mm. Origin Y=0 is the F/f body-mount station, and Z=0 is Toyota's imaginary standard line, not the ground. Axle centerlines are Y=-1693.2 and +1156.8 mm, both Z=94 mm. Wheelbase = 2850 mm.

## Repository layout

| Folder | Purpose |
|---|---|
| models/ | Archived Complete 01 baseline. Use the generator for Complete 02 |
| checkpoints/ | One prior combined model required to reproduce the final stage |
| source/ | Selected procedural Blender generators, inspections and verification scripts |
| data/ | Current design points and shock lengths; prior tables clearly separated |
| validation/ | Saved output, measured angles and WMS, contact screening, mesh inventory |
| docs/ | Handoff, roadmap, source index and prior engineering audits |
| previews/ | Current PNG renders |

Do not overwrite the current design table from a historical table. When changing a joint or component, update design coordinates, mesh, JBeam mapping (once built) and test record in the same commit.

## Quick rebuild

From the repository folder on Windows, with Blender 4.5 installed:

    powershell -ExecutionPolicy Bypass -File .\rebuild-final.ps1

If Blender is elsewhere, add -Blender followed by the full executable path. The script uses the saved pre-final checkpoint and writes to ignored source/final01/output/. It does not overwrite the tracked model. Inspect the result before replacing the authoritative model. This is an incremental repro path, not a claim that all predecessors have been rebuilt from scratch.

The public mule uses original wheel geometry. The repository contains no copied BeamNG game archive, old mod, factory service manual, or third-party reference photos. Obtain local inputs separately and review their redistribution permissions before publishing.
