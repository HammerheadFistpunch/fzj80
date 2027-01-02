# Complete 12 | HF2AV and transmission crossmember

Complete 12 replaces the triangulated shell from Complete 11 with an editable exterior reconstruction. The HF2AV scan supplied orthographic outlines, case section envelopes, output register locations, ribs and cover layout. The input plane is near scan X = 0, the broad split is around X = 134 mm, and the output axis is at scan Y = 182 mm and Z = −158 mm. The casting contours, fasteners, selector, loom and internal socket are approximations. No internal gearing is modeled. The original case height, provisional adapter and isolator remain subject to transmission fit.

The case uses separate closed, intersecting meshes for the castings and fittings. These are visual parts, not a single boolean union. The output flange cleanup welds vertices within 0.001 mm. The 31 and 38 inch shaft reference lengths, installed lengths and travel from Complete 11 remain unchanged.

The eight new vertical bolts use the existing crossmember slots. M12 hardware is estimated from the 12.5 mm slot width. Centers lie 1.3 mm inboard of nominal slot centers to clear the rail. Washers follow the curved stamping with a small display clearance. The center mount retains both anchors.

The rebuild runs source/check_case.py to check edge closure, assembly connectivity and intersections with surrounding parts. source/check_driveline.py exercises axial travel and sampled suspension poses. See validation/case12.json and validation/slip11.json. The prior scan preprocessing stage is retained as reference only.
