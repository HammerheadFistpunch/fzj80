# Complete 04 ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¢ engineering trial

Run **rebuild-final.ps1** with Blender 4.5, Python 3.12, NumPy and SciPy. It produces source/final01/output/J80_Chassis_Complete_04.blend from J80_Shocks_02.blend and regenerates validation/kinematics.csv and validation/screen.json. The binary in models, inventory, old contact lists and previews describe the prior state. All lengths below are mm. Positive heave means bump.

## Complete 04 suspension

The ownerÃ¢â‚¬â„¢s front and rear suspension photos establish the attachment order and rear passage. The rear underside reference is `11-Land-Cruiser-Old-Man-Emu-6-30-11.jpg`. The photos supply no calibrated scale. Bend centers, bar diameters, bracket clocking and link lengths are provisional. The bars are blue in the inspection views.

- Front D-bushings hang below the existing single-shear frame brackets. The short end links pin to the axle clevises. The transverse bar axis stays with the frame.
- Rear D-bushings remain on the axle saddles. Each arm turns down between the lower arm clevis and shock box, passes below the axle and rises forward to a transverse end-link bolt. The vertical end link is centered on the aft opening in the pair on the LH rail, as marked in the owner's screenshot. Its station is Y = 803.4177, a move of 226.5823 forward from Complete 03. Only the LH rail has this second opening in the checkpoint. The RH bracket mirrors that station. Rail holes, the No. 4 crossmember and the axle saddles are unchanged.
- Both new brackets follow the sloping underside of the rails and carry the stud on a horizontal shelf at Z = 193. The straight link spans 140 to its eye at Z = 53. The shelf profile, link length and under-axle bend are estimates. The underside of the bar at nominal height was at Z = -93.37 in Complete 03. Complete 04 raises it 21.24 to Z = -72.12. The centerline drop from the eye to the low bend decreases from 163.87 to 112.63.
- The rear axle clevises rotate 40Ã‚Â° forward from the checkpoint about the axle tube. The pin centers move 70.413 forward and 20.118 up. Frame pivots, shock mounts and wheel centers are unchanged. Both rear lower links shorten from 762.79 to 690.58 center to center. The straight tube takes the length change. Verify the axle pin offset and actual link span before treating these as vehicle dimensions.

For inspection, open the RearAlignment, RearMount, RearLever and RearPassage cameras or the matching PNG renders in the build output.

## What was flat

The pre-final checkpoint models the front seal and nut on a horizontal line. The initial main commit already rotates the housing 4Ãƒâ€šÃ‚Â° around the wheel centers, indexes the knuckles independently and has both bars and a straight tie rod. Measure seal to nut, never differential center to flange. Hypoid offset changes the latter even at zero inclination. The input is a **provisional** 4Ãƒâ€šÃ‚Â° each end. Positive front caster and front pinion pitch change in opposite directions as the axle rotates. They cannot both be independently corrected by rotating a rigid axle. The design assumes an 8Ãƒâ€šÃ‚Â° included clocking in side view. A loaded flange inclinometer reading, chassis rake, actual knuckle clocking, link lengths and driveline working angles are still needed. No transfer case has been located.

The solve uses unloaded design-pose constraints, not a verified curb weight. With the chassis fixed the front pinion goes from 8.10Ãƒâ€šÃ‚Â° at 60 droop through 4Ãƒâ€šÃ‚Â° at nominal to about ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢0.10Ãƒâ€šÃ‚Â° at 60 bump. Caster approaches zero at 60 droop. The first 36 of bump induces about 0.47Ãƒâ€šÃ‚Â° of road-wheel steer with a fixed sector. Recheck panhard and pitman heights before tuning steering. Do not force 4Ãƒâ€šÃ‚Â° after settling.

## Changes from the handoff

- Fixed an unintended rotation of the four pieces of RH body mount F. Only axle collections rotate. All twelve body-mount lip centers are checked against the original XY and the modeled 2 mm lip rise over each datum.
- Restored 736.6 frame-to-aft span by moving both inferred axle holes 3.009 forward together. The old pitch edit had shortened this span. All frame pivots, 185.7375 eye spacing, wheelbase and wheel surfaces stay fixed.
- The previous adjuster hit the leading arm at ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢20Ãƒâ€šÃ‚Â° sector and drag hardware hit the panhard at +15Ãƒâ€šÃ‚Â°. The **trial** moves rear steering balls 50 aft, relay ball 63 forward, turns the clamp lugs up and delays the leading-arm rise with up to 56 of downward relief. This is a packaging hypothesis. Verify the forgings on a truck. The tie tube and both end forgings stay collinear.
- The steering result is asymmetric. A ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢50 to +40Ãƒâ€šÃ‚Â° sector sweep produces roughly 22.7Ãƒâ€šÃ‚Â° right and 26.0Ãƒâ€šÃ‚Â° left inside-wheel steer. This is a test envelope, not a lock specification. Both turns give the inner wheel more angle. Check tire and frame clearance before increasing lock.

## Verification limits

The 42 rows cover independent heave, axle roll and steering cases. The solver holds rigid eye locations, minimizes front bolt-vector mismatch and rear four-link and panhard distance residuals. It reports the **largest residual component**, not material strain. At 6Ãƒâ€šÃ‚Â° roll the front needs about 5.4 mm and rear about 2.4 mm of compliance under that model. Negative compression or droop values indicate shock overtravel. A swept pose may lie beyond a bump stop. The bar is solved as two levers with a common elastic axis.

The Blender screen measures the aft opening on the LH web and checks both vertical links against its station. It checks rail pad contact, bracket continuity, and both lower-link sleeves against the design points. It transforms the front bar about the frame axis and the rear bar about its moving axle axis. The r00 through r22 columns store the solved axle rotation. Bar tubes are checked against selected axle parts, frame members, rear lower links, moving shock reservoirs and dust shields. Selected tips and link parts are checked against the moving dampers and rear lower-link tubes and welds. The steering sweep is separate at nominal ride height.

The rear passage check also samples the centerline at intervals up to 1 mm, rotates it through the solved range in steps up to 0.25°, and subtracts the 12.5 mm tube radius from the distance to selected axle hardware. The smallest estimated gap is 3.28 mm to the front of each shock box at 160 mm of droop.

These are mesh intersection checks at discrete positions. They do not establish minimum running clearance, bushing forces, spring bow, full hardware clearance, tire sweep or combined steer and travel. Expected static interfaces include clamp tabs, bolts, rubber and welds. Use the design as a simulation prototype only.
