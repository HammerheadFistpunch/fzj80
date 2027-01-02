# Complete 14 | Transmission support

Two formed steel shells run between the rails and join along the front and rear flanges. The upper pressing has a recessed landing, an offset pocket and two drawn ribs. The lower hat pressing retains access to the mount nuts through the center holes. Both outer ends have access openings. The end brackets stay with the rails when the crossmember is removed.

Each side uses two vertical outer bolts into captive nuts in the rail and two inner bolts into a welded L-bracket. The four new rail holes pierce only the bottom walls. The outer positions account for the changing rail width, bend radii and center seam. Bolt coordinates are listed in validation/crossmember14.json. The spot welds are modeled as overlapping nuggets joining the two flanges.

The automatic mount has a bonded base, two downward studs 98 mm apart, two tapered rubber blocks, a center stop and a pressed upper bridge with four attachment holes. The unmodeled transmission will connect there. The previous placeholder cradle and adapter to the case have been removed. The repaired HF2AV and propeller shaft locations are unchanged.

Crossmember station and stud spacing come from the prior model. The 790 mm overall width, 3.5 and 3.6 mm material gauges, M12 hardware, hole layout, welds, mount height and rubber profiles are fit estimates based on the supplied photos. Load capacity and stiffness have not been calculated.

Run rebuild-final.ps1 to regenerate the Blender file and checks. The crossmember check verifies closed mesh edges, eight shanks through the intended layers, stud spacing, contact between the spot welds and both pressings, and external mesh contacts with intended frame welds excluded. The driveline check includes the L-brackets and new support in both travel sweeps.
