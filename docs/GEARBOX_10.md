# Complete 10 steering gear

The five ST60440 reference views show a tall sector housing with the power cylinder beside it. The reconstruction places that cylinder inboard above the LH rail and keeps the pitman shaft at (440, −1890, 315) mm. The four mounting centers come from the existing rail bolt coordinates. The rear pads step around the spring saddle and tower wall. The existing output shaft and linkage retain the steering animation.

The casting dimensions, ports, spline detail, mounting hardware and worm angle are visual estimates. The splined input is static. No internal gearing, hydraulic plumbing, firewall or cabin-side column is modeled.

## Input path

The shaft tip is at (318.14, −1731.06, 565.27) mm. The direction toward the cabin is (−0.29230, 0.91344, 0.28317) in chassis coordinates. The coupling and intermediate shaft are clearance probes only.

At ride height, check_gearbox.py tests the stationary gear against visible exterior meshes, excluding the existing output shaft from the contact test. It then samples the projected input axis every millimeter, subtracting the test radius and another half millimeter for sample spacing. The 50 mm diameter coupling extends from 22 mm before the tip to 58 mm beyond. The 30 mm diameter intermediate shaft continues another 250 mm. See validation/gearbox.json for the minimum modeled gaps. The probes assume a straight continuation with no joint articulation. They do not establish production fit or full suspension clearance.

Run rebuild-final.ps1 with Blender 4.5, Python, NumPy and SciPy. The separate screen.py test checks moving steering parts through 141 steering frames.
