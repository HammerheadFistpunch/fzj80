# J80 front radius arms | Revision 02

Open J80_Frame12_Axles07_Arms02.blend for the fitted pair or J80_Radius_Arms_02.blend for the arms alone. Each side has a parent at the frame pivot. The OBJ uses metres, +X left, +Y rear, +Z up. Keep the MTL beside it.

The arms follow the stock Toyota arm in s-l1200.webp and the installed vehicle photos. Each arm is a single continuous mesh with three bored eyes and a curved I-section. Shells, elastomer, inner sleeves and frame packing washers are separate. The sweep, cross section, eye outside diameters and bushing details are inferred. No lift or caster correction is applied.

## Axle revision 07

The three driver-side photos taken on December 31 show a shallow, nearly straight lower edge with small reliefs and a large opening above the aft pivot. The new cheek plates use a 29 mm opening, positioned 36 mm above and 9 mm ahead of that bolt. These dimensions and the mirrored passenger-side details are estimates. The photos do not establish a new bolt height. All pivot locations and the arm bodies match Arms 02 with Axles 06.

See views/DS_bracket.png and DS_outboard.png with wheel ends hidden. The installed scene includes a separate collection for the four axle pivot bolts, washers and nuts. Hardware is illustrative, with thread detail omitted. Bore checks run before inserting bolts. The hardware interference test excludes the mounting cheeks against which the washers seat. The standalone arms and axle files omit the fasteners.

## Arm revision 02

The new arm follows a continuous lower edge beneath the aft axle eye, with a wider web, a 15 mm estimated lightening hole and a straighter frame end. Use views/Side_fit.png for the axle mount detail with wheel ends hidden.

Use Axles 07 with Arms 02 as a pair. Compared with Axles 05, the forward arm bolt is 12 mm lower and the aft bolt is 28 mm lower. Their new centers are respectively 24 and 40 mm below the axle center. These offsets are visual estimates from an angled photograph. Longitudinal spacing was recalculated to preserve center distances. Confirm the heights before treating this pose as an alignment reference. The front sway bracket, shock seat, spring pans and rear axle remain in place.

## Fit basis

- The frame pivot to axle center distance in plan is 838.2 mm (33 inches) longitudinally. The frame pivot to aft axle eye measures 736.6 mm (29 inches) in 3D.
- Axle bolt centers are 185.7375 mm apart, with 793.75 mm across the arms. Each arm moves 1.625 mm outward toward its frame pivot. The Rev 12 frame, axle centerline and wheel mounting surfaces are unchanged.
- The supplied widths are 50.8 mm at the axle and 61.9125 mm at the frame. The frame reinforcement faces are 67 mm apart. Two 2.54375 mm packing washers per frame pivot take up the difference for this study. These are modeling assumptions, not confirmed factory parts.

Pivots_mm.csv lists all centers and sleeve widths. Static_fit.json lists mesh contacts against the installed axle and frame. Sleeve ends and packing washers meet the mounts. Neither arm body intersects the surrounding meshes. Centerline and offset rays through the six bolt paths cleared the assembly. The saved bodies were checked for connected mesh and manifold edges. This is a static layout model. Travel, steering linkage, dynamic bush deformation and loads have not been tested. Frame bolts and BeamNG physics are omitted.

The axle folder includes the paired axle files and its generator (input Rev 12 frame). Rebuild the arms with Blender 4.5 using a clean J80_Frame12_Axles07.blend as the input and source/arms.py as the script. Keep finish.py beside it. This writes source/output. Run source/verify.py with Blender to recheck the saved scenes.
