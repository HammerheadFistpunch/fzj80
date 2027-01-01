# J80 stock shocks 02

Open output/J80_Shocks_02.blend for the complete chassis. This revision removes the pierced exhaust hanger, replaces both rear standoff assemblies with flush 5 mm reinforcement plates and adds frame-side radius arm bolts, washers and nuts. M18 hardware is modeled to match the existing sleeves and axle fasteners. The four axle-side fasteners are unchanged. FramePivot, Inner, Upper and RearBay show the edits.

Shocks_and_hardware.obj includes the new parts only. Use the Blender file for the deletions and the complete assembly. To reproduce, run shock.py on Rear Suspension 05 in Blender 4.5 and verify.py on the output file.

Stock shock length assumptions are unchanged from Rev 01. Rear installed shoulder-to-eye length is now 462.98 mm. Check Lengths.json for separate mounting spans and working lengths. Isolate each damper before changing the stroke empty length_mm property. Reset to default for installed view. Checks cover static fit and isolated shock stroke, not vehicle articulation or BeamNG dynamics.

https://forum.ih8mud.com/threads/compiled-80-series-suspension-component-spec-thread-shocks-coils-more.1026595/
