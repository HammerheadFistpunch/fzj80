# Rear suspension 05

Open output/J80_Rear_Suspension_05.blend. Rear_assembly.obj is the rear axle and suspension in metres. Profile.png isolates the third member.

Assumed stock pose is 4 degrees pinion nose up toward vehicle front relative to model horizontal. This is the midpoint of an estimated 3-5 degree range. The owner reported 6 degrees on the current truck. The reference surface for that measurement is unconfirmed.

Rotated the axle assembly around the hub line Y 1156.8 Z 94 mm. Frame pickups remain fixed. Link lengths in output/Links.json are derived fits at this pose. Coils transition from pitched lower pans to fixed upper seats. The revised pickup table is output/Geometry_mm.csv. Files at the package root are Rev 04 inputs for pitch.py. Use Blender 4.5 to run pitch.py on the Rev 04 assembly and verify.py on the saved Rev 05 file.

Static mesh checks only. Checks.json gives sampled surface gaps in mm and the verified pinion angle. The upper RH link has about 9.3 mm clearance to the locker motor. No suspension sweep or BeamNG validation.
