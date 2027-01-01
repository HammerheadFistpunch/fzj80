# Complete 02 • engineering trial

Run **rebuild-final.ps1** with Blender 4.5, Python 3.12, NumPy and SciPy. It produces source/final01/output/J80_Chassis_Complete_02.blend from J80_Shocks_02.blend and regenerates validation/kinematics.csv and validation/screen.json. The binary in models, inventory, old contact lists and previews describe the prior state. All lengths below are mm. Positive heave means bump.

## What was flat

The pre-final checkpoint models the front seal and nut on a horizontal line. The initial main commit already rotates the housing 4° around the wheel centers, indexes the knuckles independently and has both bars and a straight tie rod. Measure seal to nut, never differential center to flange. Hypoid offset changes the latter even at zero inclination. The input is a **provisional** 4° each end. Positive front caster and front pinion pitch change in opposite directions as the axle rotates. They cannot both be independently corrected by rotating a rigid axle. The design assumes an 8° included clocking in side view. A loaded flange inclinometer reading, chassis rake, actual knuckle clocking, link lengths and driveline working angles are still needed. No transfer case has been located.

The solve uses unloaded design-pose constraints, not a verified curb weight. With the chassis fixed the front pinion goes from 8.10° at 60 droop through 4° at nominal to about −0.10° at 60 bump. Caster approaches zero at 60 droop. The first 36 of bump induces about 0.47° of road-wheel steer with a fixed sector. Recheck panhard and pitman heights before tuning steering. Do not force 4° after settling.

## Changes from the handoff

- Fixed an unintended rotation of the four pieces of RH body mount F. Only axle collections rotate. All twelve body-mount lip centers are checked against the original XY and the modeled 2 mm lip rise over each datum.
- Restored 736.6 frame-to-aft span by moving both inferred axle holes 3.009 forward together. The old pitch edit had shortened this span. All frame pivots, 185.7375 eye spacing, wheelbase and wheel surfaces stay fixed.
- The previous adjuster hit the leading arm at −20° sector and drag hardware hit the panhard at +15°. The **trial** moves rear steering balls 50 aft, relay ball 63 forward, turns the clamp lugs up and delays the leading-arm rise with up to 56 of downward relief. This is a packaging hypothesis. Verify the forgings on a truck. The tie tube and both end forgings stay collinear.
- Straightened the bearing runs of the estimated 28/25 solid bars. With the original rear eye, the link missed closure by 35.6 at 60 droop. The trial routes the rear lever over the shock box and uses a longer inclined link. Both ends solve within 0.01 in sampled poses. Confirm actual bar diameter, shape, carrier offsets and link articulation.
- The steering result is asymmetric. A −50 to +40° sector sweep produces roughly 22.7° right and 26.0° left inside-wheel steer. This is a test envelope, not a lock specification. Both turns give the inner wheel more angle. Check tire and frame clearance before increasing lock.

## Verification limits

The 42 rows cover independent heave, axle roll and steering cases. The solver holds rigid eye locations, minimizes front bolt-vector mismatch and rear four-link and panhard distance residuals. It reports the **largest residual component**, not material strain. At 6° roll the front needs about 5.4 mm and rear about 2.8 mm of compliance under that model. Negative compression or droop values indicate shock overtravel. A swept pose may lie beyond a bump stop. The bar is solved as two levers with a common elastic axis.

The Blender screen measures the saved mesh, checks selected steering parts at the solved steering positions and rotates bars against axle-fixed geometry. It does not certify all 1,580 solids. The damper, spring bow, rotating end hardware, combined steer and travel, dynamic shock clearance, tire sweep, clamp interfaces, internal contact and real-world bushing forces remain open. Static intersections at bolts, rubber and welds need engineering review. Use the design as a simulation prototype only.
