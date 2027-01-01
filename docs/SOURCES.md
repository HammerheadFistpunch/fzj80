# Source map and provenance

## Main asset and incremental regeneration

Open models/J80_Chassis_Complete_01.blend. For a clean regeneration of the latest pass, run the root rebuild-final.ps1; it loads checkpoints/J80_Shocks_02.blend and executes source/final01/final.py. It writes the new blend, renders and contact/length reports into the ignored source/final01/output directory. The included final audit prints selected pair intersections, if any; it is not a quantitative minimum clearance test.

For mesh measurements without editing the scene:

    & "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b models/J80_Chassis_Complete_01.blend --python-exit-code 1 -P source/inspect_model.py

This writes validation/current_mesh_measurements.json and validation/mesh_inventory.csv. Origin and units are unchanged. Mesh centroids are not always physical pivot centers. The current_design_points_mm.csv is assembled from prior design tables and final stage transforms, not a complete mesh-derived joint calibration. Keep both records.

## Upstream procedural source sequence (retained for maintainability)

The selected scripts are original geometry generators, some developed interactively. They are retained in their stage-relative layout and refer to Blender's active input scene and paths relative to their own files. This sequence documents the expected build dependencies, not a newly verified full rebuild. The pre-final checkpoint is supplied so the critical latest pass can be run directly.

| Stage | Input scene | Entry script under source/ | Expected assembled output under stage output/ (or deliverable/) |
|---|---|---|---|
| Frame 12 | Blender factory startup | rev12/build_frame_rev12.py | deliverable/J80_Frame_Precision_rev12.blend |
| Axles 07 | Frame 12 | arms03/axle/build.py | J80_Frame12_Axles07.blend |
| Radius arms 02 | Axles 07 | arms03/arms.py | J80_Frame12_Axles07_Arms02.blend |
| Front 07 | Radius arms 02 | front07/front.py | J80_Front_Suspension_07.blend |
| Rear 01 | Front 07 | rear01/rear.py | J80_Rear_Suspension_01.blend |
| Rear 02 | Rear 01 | rear02/box.py | J80_Rear_Suspension_02.blend |
| Rear 03 | Rear 02 | rear03/box.py | J80_Rear_Suspension_03.blend |
| Rear 04 | Rear 03 | rear04/mount.py | J80_Rear_Suspension_04.blend |
| Rear 05 | Rear 04 | rear05/pitch.py | J80_Rear_Suspension_05.blend |
| Shocks 02 | Rear 05 | shock02/shock.py | J80_Shocks_02.blend |
| Final 01 | Shocks 02 | final01/final.py | J80_Chassis_Complete_01.blend |

Run upstream stages from Blender background mode with the appropriate previous scene, e.g. blender -b <input.blend> --python-exit-code 1 -P <script.py>. Frame uses --factory-startup. Front07 expects its original native_fit.json under its output folder (it is tracked despite the output ignore rule). Rear05 uses its supplied root Geometry_mm.csv and Links.json as the original pre-pitch inputs. Its final tables are separately retained under data/historical/rear05. Other source helper scripts sit alongside their entry scripts. The earlier verification scripts were stage-specific; read them before running on a different scene. Do not use the historical output tables as current design data.

Earlier revision filenames and comments sometimes retain prior revision numbers because later geometry passes reused those scripts. Refer to directory stage and final filename rather than header comments. Intermediate scene files and obsolete preview/OBJ exports were intentionally omitted. If an upstream stage requires historical interactive state, retrieve the exact stage checkpoint from the local workspace.

## Local inputs (not distributed in this repository)

These paths are for the owner's existing workspace. Retain on your own storage or add them privately as permitted. No external game/mod data, copyrighted manuals or third-party references were copied into this repo.

| Local workspace location | Use |
|---|---|
| S:/GPT/Frame and S:/GPT/Frame/Photo | Frame dimensions, stampings, mounting shapes, reference photos |
| S:/GPT/docs/FSM_Cruiser | Factory manual PDF reference, including 1996 RM451U illustrations where applicable |
| S:/GPT/docs/LEMON 1997 Toyota Land Cruiser | HTML service manual and illustrations |
| S:/GPT/axles/front and rear | Housings, pumpkin and third member, radius arm brackets, sway, knuckle and lock actuator references |
| S:/GPT/Suspension/front/Radius arms | Owner photos and stock forged arm shape |
| S:/GPT/Suspension/front/Latereral arm, steering and drag link | Linkage, panhard, steering and kingpin references |
| S:/GPT/Suspension/rear | Rear link/shock/bracket photographs; aftermarket Delta Panhard relocation kit appears in photos but is excluded from stock design intent |
| S:/GPT/ToyotaLandCruiserJ80HHFP and cleaned/factory-engine ZIPs | Original local standalone mod branch; wheels/tires and later body and drivetrain integration; not copied |
| S:/GPT/interior_work/rev36 | Latest separate cabin work, previews and source; not included or aligned to this chassis yet |
| S:/GPT/_j80_matrix_work | All original intermediate build directories, logs and model checkpoints; untouched |
| S:/GPT/outputs | Prior packages, snapshots and audits; untouched |
| Locally installed BeamNG, vehicles/common and other vanilla archives | Inspect locally for authorized references, stock mechanics and runtime APIs. Do not commit unpacked game content. Earlier audit inspected 0.41.0.0.332972. |

Factory frame dimensional basis: 1990–2003 Land Cruiser alignment document printed pp. 350–351, 1995–1997 model; see data/historical/rev12/J80_Frame_Hardpoints_1995-1997.csv. For early model differences see older audit. Source alignment report distinguishes physical mounts from reference geometry.

Steering and suspension source notes are included in historical README files. Coil/shock reference:
https://forum.ih8mud.com/threads/compiled-80-series-suspension-component-spec-thread-shocks-coils-more.1026595/
Other original links and references are retained within docs/historical and source stage READMEs.

## Version control

Initialize your own Git repository from this folder, or copy its contents into your managed repo. This handoff did not create a Git repository, choose a license, or push a remote branch. Consider Git LFS for .blend files (models and checkpoints), particularly if you expect many incremental binary revisions. The files are individually below GitHub's normal 100 MB single-file limit; using LFS is optional but helpful for future revision history. Set up LFS intentionally before the first add if using it. The provided .gitattributes currently just marks binaries; it does not require LFS. Keep generated meshes, test logs, local game content and unlicensed donor assets out of source control.

Tag this initial handoff as a visual baseline (e.g. chassis-visual-01). Record geometry, node IDs, tuning and validation changes in future commits. Keep data for both factory reference and current owner vehicle, without conflating the two.

**Handoff verification:** Ran rebuild-final.ps1 from the repo folder on Blender 4.5.9 successfully. The rebuilt contact and front shock length JSON files have identical SHA-256 hashes to the archived final reports. The audit printed the same 1,580 visible mesh count and the same front angle values. The rebuild log is saved in validation/final01. No claim of byte-identical blend or full upstream replay.
