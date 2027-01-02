# Complete 13 | HF2AV scan repair

The chassis uses the original HF2AV scan with faces added along its open boundaries. The scan stays at the Complete 11 pose. The crossmember hardware, mount, output centers, slip-joint placement and steering remain in place. The scan_patch face attribute in Blender identifies the new triangles.

The standalone STL retains all 513,186 source triangles in their original order and coordinates. It adds 58,614 triangles across 649 boundary loops. Each edge now has two incident faces. The 19 original scan islands remain distinct. The installed asset excludes three end pieces where the chassis already has working output hardware.

**Visual reference only.** Filling the boundaries leaves some intersecting surfaces around folded features. The intersection screen found 5,106 nonadjacent triangle pairs in the standalone mesh and 4,301 in the installed scan. These are internal scan issues. The chassis clearance test checks other objects separately. See validation/scan13.json and validation/case13.json.

## Rebuild

Run rebuild-final.ps1 from the repository with Blender 4.5, NumPy and SciPy. The normal build loads data/hf2av_filled.npz directly. It does not require the original STL.

To regenerate the scan asset from the same binary STL, run the following from the repository root with the scan path in $scan and the Blender executable in $Blender.

```powershell
& $Blender -b --factory-startup --python-exit-code 1 -P source/repair_scan.py -- $scan
python source/export_scan.py $scan
```

The exporter checks the original coordinates and edge counts before writing build/HF2AV_Filled_13.stl and the installed asset. Other scan revisions may require different component selection.
