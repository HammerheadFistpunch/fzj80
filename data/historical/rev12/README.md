# J80 frame Rev 12

Only the two front stabilizer brackets changed. Open J80_Frame_Precision_rev12.blend in Blender 4.5 or use the assembled OBJ with its MTL. OBJ units are metres, X left, Y rearward, Z up. The blue springs are inspection gauges.

Each 7.9375 mm cup opens against the inner vertical rail web. The free wall retains the 14 mm hole at X +/-274.833, Y -1320, Z 228.410 mm. The two sides are mirrored about the bore station. The roof is integral and the bottom remains open. Welds are represented by contact without bead geometry. The link reference in photo_derived_link_axes remains at its previous eye center, distinct from the plate bore. See Outer.png and Under.png.

Both angled sides and the sloped top of each cup contact the rail with 0.2 mm modeled engagement. Both cups are closed manifold solids. Only the corresponding rail intersects each bracket. All 218 other assembled objects match Rev 11 vertex positions in OBJ. Profile, radius and weld extent are photo estimates. No link hardware, motion test, weld strength calculation or physical fit verification. This is a reference model.

Run source/build_frame_rev12.py in Blender 4.5 with factory startup to regenerate the assembly. Run source/review.py on the resulting blend to check contacts and render the views.
