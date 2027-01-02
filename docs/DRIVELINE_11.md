# Complete 11 driveline

Installed spans are straight-line distances between flange centers at ride height. The specified 31 and 38 inches are reference lengths. Fitting the full-size case between existing pinions required adding 65.956 mm per shaft to the large-tube side. The two increments were solved equal. The shaft lengths become 853.356 and 1031.156 mm. Neither differential moved.

## Component references

The supplied 37110-6A060 STEP assembly supplied the 45 mm face-to-journal offset, 65 mm main tube, 69.5 mm end steps, 40 mm sliding member, 29 mm ear bores and 66 mm square case-end pattern. The model uses parametric reconstructions with simplified yoke contours, bearing cups, retaining rings, balance weights, grease fittings and welds. The axle flanges follow the existing 82 mm bolt circle. The telescoping sections were lengthened for the requested stroke. Internal bearing and spline details are illustrative.

The HF2AV casting comes from the supplied hf2av_aligned.stl scan. Scale is one scan unit per millimeter. The original cast surface includes scan noise and incomplete areas. Small disconnected fragments and the rough end flanges were removed. Modeled output flanges use the observed stations −139 and +312.5 mm. The assumed centerline is 182 mm to the passenger side, 220 mm high at the scan origin and pitched down toward the rear by 4 degrees. Case placement, adapter, isolator and cradle are provisional pending transmission and engine fit. The two crossmember holes are 98 mm apart. This is a visual assembly, with no internal transmission mechanism.

## Motion

The front female sleeve follows the axle. The rear sleeve stays at the case. Select either J80 axle center empty and translate or rotate it in Blender. The pivot targets track the axle flange. Rigid shaft halves follow the line between the U-joints. Locked tracks orient the crosses. The sliding fork empty displays extension_mm, positive for extension. Undo any manual axle motion after inspecting. The steering timeline remains a ride-height steering study. Moving an axle manually does not solve the whole suspension.

The design range is ±63.5 mm from neutral, 127 mm overall. The modeled 128 mm neutral engagement leaves 64.5 mm at full extension and about 5.5 mm of internal space at full compression. The rig follows imposed positions beyond the design range without limiting axle motion. The bench clip isolates the front shaft and cycles this full range.

Validation files list flange centers and spans, measured slide values, and contact pairs. The first three tests per shaft impose axial offsets of −63.5, 0 and +63.5 mm. Remaining tests apply 12 sampled chassis suspension transforms per axle. Tests cover shaft alignment, relative movement, the case and mount, adjacent crossmembers and selected moving shaft components. They do not model torque, high-speed balance or stress. The animation shows geometric motion only.

Run rebuild-final.ps1 to build from the included checkpoint and cleaned scan data. To preprocess the original scan again use python source/prep_hf2av.py followed by the path to hf2av_aligned.stl.
