"""J80 design pose closure. Python 3, NumPy, SciPy. Lengths in mm, degrees externally."""
import csv, json
from pathlib import Path
import numpy as np
from numpy.linalg import norm
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
def read_points():
    with (DATA/"current_design_points_mm.csv").open(encoding="utf-8-sig") as f:
        return {(a,k):np.array(row[:3],float) for a,k,*row in list(csv.reader(f))[1:]}
P = read_points()
SHOCKS = json.loads((DATA/"shock_lengths_mm.json").read_text())
SIDES = ("LH","RH")
def spin(a,d):
    return Rotation.from_rotvec(np.deg2rad(d)*a/norm(a)).as_matrix()
X,Y,Z = np.eye(3)
def pair(a,lo,hi):
    return P[a,lo],P[a,hi]
def unit(a):
    return a/norm(a)
def axle(which,travel,roll):
    """Prescribed heave/roll, solve lateral and longitudinal migration, pitch and yaw.
    Residual when overconstrained is center distance error, not rubber stress."""
    front = which=="Front"
    C = sum(P[which.lower(),s+" WMS"] for s in SIDES)/2
    if front:
        links = [(P["front radius arm",s+" "+k],P["front radius arm",s+" frame"])
                 for s in SIDES for k in ("forward","aft")]
        pan = pair("01 Panhard","RH axle","LH chassis")
    else:
        links = [pair(f"Rear {s} {k} link","Axle","Frame") for s in SIDES for k in ("lower","upper")]
        pan = pair("Rear panhard","Axle","Frame")
    def pose(u):
        dx,dy,pitch,yaw = u[:4]
        R = spin(Z,yaw) @ spin(Y,roll) @ spin(X,pitch)
        return R,lambda p:C+[dx,dy,travel]+R@(p-C)
    def residual(u):
        R,m = pose(u)
        pan_error=norm(m(pan[0])-pan[1])-norm(pan[0]-pan[1])
        if front:
            # Compare the two bolt centers on a rigid arm, allowing lateral swing.
            # A distance-only triangle can flip through the nearly collinear eyes.
            errors=[]
            for i,(p,q) in enumerate(links):
                j=4+2*(i//2)
                errors.extend(m(p)-q-spin(Z,u[j+1])@spin(X,u[j])@(p-q))
            return errors+[pan_error]
        return [norm(m(p)-q)-norm(p-q) for p,q in links]+[pan_error]
    sol=least_squares(residual,[0.]*(8 if front else 4),xtol=1e-12,gtol=1e-11)
    assert sol.success
    R,m=pose(sol.x)
    axis = R@spin(X,4 if front else -4)@(Y if front else -Y)
    result=dict(axle=which,heave=travel,roll=roll,dx=sol.x[0],dy=sol.x[1],
                yaw=sol.x[3],pinion=np.rad2deg(np.arcsin(axis[2])),
                closure_max=max(abs(sol.fun)),pan_error=sol.fun[-1])
    # Save the solved axle transformation for the Blender bar sweep.
    for i in range(3):
        for j in range(3): result[f"r{i}{j}"]=R[i,j]
    for s in SIDES:
        label=which+" "+s+" shock"
        b,t=pair(label,"lower","upper")
        length=SHOCKS[label]["installed_mm"]+norm(m(b)-t)-norm(b-t)
        result[s+"_compression"]=length-SHOCKS[label]["compressed_mm"]
        result[s+"_droop"]=SHOCKS[label]["extended_mm"]-length
        bar=which.lower()+" sway "+s
        d,e=pair(bar,"D-bushing center","bar end eye")
        if front:
            # Direct eye at the moving axle. The ball stays fixed and the
            # D-saddle can swing in two planes. Solve the near-neutral branch.
            q=P[bar,"frame ball center"]
            target=m(e)
            def center_at(theta):
                return target-spin(X,theta[0])@(e-d)
            def link(theta):
                return norm(center_at(theta)-q)-norm(d-q)
        else:
            q=P[bar,"frame stud"]
            def link(theta):
                return norm(m(d+spin(X,theta[0])@(e-d))-q)-norm(e-q)
        seed=np.rad2deg(np.arctan2(d[2]-target[2],d[1]-target[1])-np.arctan2(d[2]-e[2],d[1]-e[1])) if front else 0.
        arm=least_squares(link,[seed],bounds=(-65.,65.))
        if front:
            center=center_at(arm.x)
            assert center[2]<q[2], "Inverted front hanger"
            result[s+"_ball_swing"]=np.rad2deg(np.arccos(np.clip(unit(d-q)@unit(center-q),-1,1)))
            for k,v in zip("xyz",center-d):result[s+"_saddle_d"+k]=v
        result[s+"_lever"]=arm.x[0]
        result[s+"_link_error"]=abs(link(arm.x))
    result["twist"]=result["LH_lever"]-result["RH_lever"]
    return result,R,m

def steering(R,m,sector):
    c,p=P["04 Pitman","sector"],P["05 Drag link","pitman ball center"]
    pit=c+spin(Z,sector)@(p-c)
    drag=P["05 Drag link","RH relay ball center"]
    ties=[P["02 Tie rod",s+" ball center"] for s in SIDES]
    axes=[pair("08 "+s+" knuckle","lower bearing center","upper bearing center") for s in SIDES]
    def rotate(i,a,p):
        lo,hi=axes[i]
        return m(lo+spin(hi-lo,a)@(p-lo))
    def residual(a):
        return [norm(rotate(1,a[1],drag)-pit)-norm(drag-p),
                norm(rotate(0,a[0],ties[0])-rotate(1,a[1],ties[1]))-norm(ties[0]-ties[1])]
    sol=least_squares(residual,[sector*.72]*2,bounds=(-55,55))
    result=dict(sector=sector,steer_closure=max(abs(sol.fun)))
    for i,s in enumerate(SIDES):
        lo,hi=axes[i]
        # Tangent to the wheel plane at the road, with nominal 1 deg camber and 0.2 total toe-in.
        sign=1 if i==0 else -1
        normal=spin(Z,-sign*.1)@spin(Y,sign*1.)@(sign*X)
        direction=sign*np.cross(R@spin(hi-lo,sol.x[i])@normal,Z)
        axis=R@(hi-lo)
        result[s+"_steer"]=np.rad2deg(np.arctan2(direction[0],-direction[1]))
        result[s+"_caster"]=np.rad2deg(np.arctan2(axis[1],axis[2]))
        result[s+"_kingpin"]=sol.x[i]
    result["toe_delta"]=result["LH_steer"]-result["RH_steer"]
    return result

def rack_sweep():
    # Keep the pitman on the continuous near-center branch. Find both stops by wheel heading.
    from scipy.optimize import brentq
    R=np.eye(3)
    pose=lambda sector:steering(R,lambda p:p,sector)
    lo=brentq(lambda u:pose(u)['RH_steer']+35,-60,-30)
    hi=brentq(lambda u:pose(u)['LH_steer']-35,30,55)
    sectors=np.r_[np.linspace(lo,0,71)[:-1],np.linspace(0,hi,71)]
    return sectors

def run():
    rows=[]
    for which,heaves in [("Front",[-75,-60,-30,0,20,36,60,80]),("Rear",[-160,-120,-60,0,50,90,104,120])]:
        for h,r in [(h,0) for h in heaves]+[(0,r) for r in (-6,-3,3,6)]:
            row,R,m=axle(which,h,r)
            for sector in (rack_sweep() if which=="Front" and not h and not r else [0]):
                extra=steering(R,m,sector) if which=="Front" else {}
                rows.append({k:round(float(v),9 if k.startswith("r") else 5) if k!="axle" else v for k,v in (row|extra).items()})
    with (ROOT/"validation/kinematics.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        if r["roll"]==r["heave"]==r.get("sector",0)==0:
            assert abs(r["pinion"]-4)<1e-4 and r["closure_max"]<.001 and abs(r["twist"])<.001
    assert max(r.get("steer_closure",0) for r in rows)<.01
    assert max(r[s+"_link_error"] for s in SIDES for r in rows)<.01
    return rows
if __name__=="__main__":
    print(len(run()),"poses")
