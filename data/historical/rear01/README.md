# J80 rear suspension | Revision 01

Open output/J80_Rear_Suspension_01.blend in Blender 4.5. The assembly retains the frame and axles from J80_Front_Suspension_07.blend. Layout.png isolates the axle. Rear.png shows the installed panhard. Links.png, Upper.png, Spring.png and Panhard.png show details. Rear_parts.obj and its MTL contain only the seven new assemblies in metres.

## Fit

Geometry_mm.csv records the ten pivot centers and four seat centers in millimetres. Positive X is left, Y rearward and Z up. The link eyes center between existing bracket faces. Frame references are G/g, I/i and J from the Rev 12 hardpoint table. The rear diagram G00124262.gif informed the layout. Center distances from these pickups are 340.85 mm upper, 770.08 mm lower and 1012.57 mm panhard. Tube diameters, bushings, hardware and weld profiles are estimates.

Installed coil seat spacing is 304.62 mm. Isolate a spring before setting Free length to 1. Both springs use 139.7 mm ID. The 476.25 mm free length with 15.5 mm wire is provisionally on the left and 469.9 mm with 15.2 mm wire on the right. The side assignment, 6.25 turns, pitch distribution and rate metadata are provisional.

## Checks

Checks.json contains sampled vertex-to-surface gaps in mm. At this pose the RH upper tube clears the locker motor by about 20.2 mm and the panhard clears the differential bowl by 48.3 mm. Both spring ends are within 0.01 mm of their seats. The build checks new meshes against other groups and existing visible rear geometry. The contacts in touch.json are sleeves and washers against their brackets. No travel sweep or BeamNG physics test was performed. This is a visual model without JBeam.

To rebuild, run rear.py in Blender against the original front 07 assembly. Run verify.py on the resulting saved file with its accompanying output tables.

## Spring references

https://forum.ih8mud.com/threads/compiled-80-series-suspension-component-spec-thread-shocks-coils-more.1026595/

https://forum.ih8mud.com/threads/what-is-the-diameter-of-the-springs.465766/
