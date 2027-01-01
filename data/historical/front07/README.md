# J80 front suspension and axle pinions | 07
Open J80_Front_Suspension_07.blend in Blender 4.5. The assembly builds on Frame 12, Axles 07 and Arms 02. Front_parts.obj and its MTL contain only the additions, in metres at the same origin. X positive is driver left, Y negative is forward and Z positive is up. Geometry_mm.csv lists the construction points. Front.png is the installed view. Steering.png omits frame and coils. Knuckle.png and Forging.png isolate the passenger steering arm. Below.png shows both steering links.

## Rev 07 | Front panhard and drag link
The right-hand axle pivot moved 25 mm up and 10 mm rearward from Rev 06. Its new position is (-503, -1823.2, 162) mm. The bracket is a compact double-shear clevis with a drilled apron and two folded returns. The 39 mm sleeve and bracket proportions are estimated from the four supplied photos. The arm rises over the passenger radius-arm crown, returns toward the axle and then sweeps forward around the differential. The driver-side frame pivot, knuckle points, and pitman ball center are unchanged. The drag link and both straight end forgings share a single axis. The damper takeoff follows that axis. The rear steering cross tube remains as in Rev 06.

Plan.png and Bends.png omit the frame, springs, damper and gear to show routing. Mount.png hides the drag link to expose the clevis. Front.png shows the installed assembly. The parts OBJ includes the revised bracket. Remove the earlier F Track rod pieces if assembling separate parts. The complete blend already includes all replacements.

Approximate static gaps in mm from the modeled meshes
- Drag link to panhard including hardware 16.2
- Drag link to axle clevis 20.4
- Panhard to passenger radius mount 28.6
- Panhard to differential bowl 16.7
- Pivot hardware to spring pan 4.8

## Retained from Rev 06
The front pinion center is now 50 mm above and 34 mm toward the driver from its differential center. The rear remains 50 mm below and 34 mm toward the passenger. The front is the inverse of the modeled rear offset. These are estimates. Both shafts remain longitudinal. FrontProfile.png and RearProfile.png isolate the castings. FrontAxis.png looks forward and RearAxis.png looks back. The two profile views omit the surrounding axle hardware.

Both external E-lockers use the same actuator geometry and sit on the passenger side. They are separate Blender collections. The rear has its own mounting adapter. The original rear casting profile is retained. This is a visual model without internal gears, wiring or powered operation.

The straight tie-rod tube is 36 mm lower in this revision. The drop is in the short forged ends. Its centerline is now at Z 75 mm and its two pivots stay at Z 111 mm. This is a fit assumption pending physical confirmation. The knuckle arms, 13 degree SAI and nominal 3 degree caster are unchanged. Pinions.obj includes 82 driveline and actuator parts in assembly coordinates. The Blender assembly is complete.

The upper and lower races define 13 degrees of inward inclination in front projection. The model retains 3 degrees of caster in side projection. The old trunnions already followed this line. These replacements include bearing pockets, cups, cones, rollers, journals, shims, upper caps and lower pad hardware. The inclined arm sections ease back to level at the ends. The seat faces are horizontal individually. The front and rear seats are at different heights. Kingpin.png and Twist.png omit the housings, cups and adjacent parts to show this relationship. The upper swivel wiper and retainer are relieved and their nearby screws are repositioned. The assembled Blender file includes those edits. The OBJ contains only new components.
 
Based on the supplied Toyota RM451U illustrations R08387, R08388 and the knuckle exploded view, the steering diagram and part 45612-60110 photos. Bearing detail and transitions are modeled estimates for visualization, not production dimensions. Knuckle components overlap at their fitted and cast interfaces. The saved-model measurements are in angle_check.json.

## Layout
The adjustable panhard uses sleeved rubber eyes as in the supplied aftermarket photo. The first dogleg takes the bar forward past the passenger radius clevis and over the bowl. Steering ends use separate boots, sockets and studs. Use the four XYZ ball centers as spherical pivots when building the physics. Threads and boots are visual detail. The cross tube runs above both radius arms and runs straight under the pinion. The forward drag link clears the axle track bracket. The damper takeoff is on the pitman-side end forging with the other eye on a fabricated bracket against No. 1 crossmember. Routing follows the supplied truck views and LEMON G00122326. End offsets, damper length, tube sizes, hardware and gear axis remain estimates.

The assembly copy has a round rod exit through the driver's lateral bracket return and a relief at the upper aft steering sleeve in the LH tower saddle and side wall. The source frame and pickup locations are unchanged.

## Steering references
native_fit.json is a BeamNG flexbody fragment for pickup_steeringbox_4link and pickup_pitman_4link from vehicles/common/pickup/pickup_common.DAE. The two hidden empties carry the same transforms. The 180 degree yaw makes the arm face forward. The estimated donor shaft center is (314.99, -1825.05, 458.37) mm, mapped to (440, -1890, 315). The outer center maps to (410.43, -2024.26, 262.8). The Blender and OBJ solids are original fit proxies. Keep the adapter hardware and omit the proxy bodies when using the game references. The Toyota node groups in the fragment still require JBeam construction. No game assets embedded.
https://documentation.beamng.com/modding/vehicle/sections/flexbodies/

## Spring assumptions
Select either coil in isolation and set the Free length shape key to 1 to inspect the unloaded spring. Return it to 0 for assembly. The front shock remains independent. These are selected reported 1997 variants, with estimated end pitch and an assumed 114.3 mm ID. LH uses 495.3 mm free length, 14.478 mm wire and 8.25 turns. RH uses 482.6 mm, 14.2494 mm and 7.5 turns. The reported 162 lbf/in per front spring is provisional metadata only (about 28.37 kN/m).
https://forum.ih8mud.com/threads/compiled-80-series-suspension-component-spec-thread-shocks-coils-more.1026595/
https://forum.ih8mud.com/threads/compiled-80-series-suspension-component-spec-thread-shocks-coils-more.1026595/page-31
https://forum.ih8mud.com/threads/what-is-the-diameter-of-the-springs.465766/

## Verification
All 330 suspension solids and 82 revised driveline pieces passed the manifold edge check. gaps.json samples vertices against opposing mesh surfaces in both directions in mm. Static estimates are 20.5 mm to the radius arms, 15.1 mm to the front third member assembly, and 19.1 mm to the lower shock bracket. See angle_check.json for flange position and bearing checks. Check the tie rod first under steering lock. touch.json records surface intersections across groups including fastener interfaces, seated hardware and LH rubber isolator contact. The check excludes same-group details and mating parts within the driveline set. This is a static fit study. No steering sweep, bump, droop, spring loads or in-game behavior validated. Sway bar is deferred.

To rebuild, place native_fit.json in output alongside the scripts' working path (output/native_fit.json). Run Blender in background on the previous J80_Frame12_Axles07_Arms02.blend with -P front.py. Run verify.py from the same directory on the newly saved blend to measure the bearing centers and joint seats.
