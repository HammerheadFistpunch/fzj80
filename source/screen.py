"""Blender mesh checks on Complete 02. Use after kinematics.py."""
import bpy,csv,math,json
from pathlib import Path
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
objects={o.name:o for o in bpy.context.scene.objects if o.type=="MESH" and not o.hide_render}
def points(n):
    o=objects[n]
    return [o.matrix_world@v.co*1000 for v in o.data.vertices]
def center(n):
    vs=points(n)
    return sum(vs,V())/len(vs)
def angle(prefix,sign):
    v=center(prefix+" Pinion nut")-center(prefix+" Pinion seal")
    return math.degrees(math.atan2(v.z,sign*v.y))
def tree(n,transform=None):
    vs=points(n)
    if transform:vs=[transform(v) for v in vs]
    return BVHTree.FromPolygons(vs,[p.vertices[:] for p in objects[n].data.polygons])
def rot(c,axis,d):
    mat=Matrix.Rotation(math.radians(d),3,axis)
    return lambda p:c+mat@(p-c)
def move(a,b,x,y):
    mat=(b-a).rotation_difference(y-x)
    return lambda p:x+mat@(p-a)
def find(prefix):
    return [n for n in objects if n.startswith(prefix)]
def hits(t,targets):
    return sorted(n for n,T in targets.items() if t.overlap(T))
P={(a,k):V(list(map(float,row[:3]))) for a,k,*row in list(csv.reader((root/"data/current_design_points_mm.csv").open(encoding="utf-8-sig")))[1:]}
out={"pinions_deg":[angle("F",1),angle("R",-1)],"meshes":len(objects)}
out["body_lips_error_mm"]={}
with (root/"data/historical/rev12/J80_Frame_Hardpoints_1995-1997.csv").open(encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        k=row["point_id"]
        if k.upper() not in "ADFHKL":continue
        expected=V([float(row[u]) for u in ("x_mm_left_positive","y_mm_rear_positive","z_mm_reference")])
        out["body_lips_error_mm"][k]=(center(k+" rolled aperture lip")-expected-V((0,0,2))).length
assert len(out["body_lips_error_mm"])==12 and max(out["body_lips_error_mm"].values())<.01
for a in out["pinions_deg"]:assert abs(a-4)<.01
for s in ["LH","RH"]:
    f,a,b=[center(s+" "+k+" crush tube") for k in ("forward","aft","frame")]
    v=center("08 "+s+" knuckle upper outer race")-center("08 "+s+" knuckle lower outer race")
    out[s]=dict(span=(a-b).length,spacing=(f-a).length,caster=math.degrees(math.atan2(v.y,v.z)),sai=math.degrees(math.atan2(abs(v.x),v.z)))
    assert abs((a-b).length-736.6)<.01 and abs((a-f).length-185.7375)<.01
    for k,val in zip(("forward","aft","frame"),(f,a,b)):
        assert (P['front radius arm',s+' '+k]-val).length<.01
for ax in ("F","R"):
    xs=[v.x for side in ("LH","RH") for v in points(ax+" "+side+" WMS")]
    out[ax+"_wms"]=max(xs)-min(xs)
    assert abs(max(xs)-min(xs)-1612.9)<.01
out["tie_axis_max_mm"]=max(abs(center(n).z-75) for n in find(("02 Tie rod cross tube","02 Tie rod straight forged end")))
assert out["tie_axis_max_mm"]<.01
rows=list(csv.DictReader((root/"validation/kinematics.csv").open()))
targets={n:tree(n) for n in find(("F ","09 Panhard","01 Panhard","Front stabilizer","Front LH shock","Front RH shock","07 Coil","LH | forged","RH | forged","LH aft ","RH aft ","LH forward ","RH forward ","LH tall formed","RH tall formed")) if not objects[n].users_collection[0].name.startswith("F 05")}
out["steer_contacts"]={}
for row in rows:
    if not row["sector"] or float(row["roll"]) or float(row["heave"]):continue
    sec=float(row["sector"])
    pivots=[]
    clashes={}
    for s in ["LH","RH"]:
        a,b=[P["08 "+s+" knuckle",k+" bearing center"] for k in ["lower","upper"]]
        transform=rot(a,b-a,float(row[s+"_kingpin"]))
        t=P["02 Tie rod",s+" ball center"]
        pivots.append((t,transform(t)))
        for n in find(("08 "+s+" knuckle swept","08 "+s+" knuckle relay horn")):
            h=hits(tree(n,transform),targets)
            if h:clashes[n]=h
    (a,x),(b,y)=pivots
    d=P["05 Drag link","RH relay ball center"]
    p=P["05 Drag link","pitman ball center"]
    q=rot(P["04 Pitman","sector"],'Z',sec)(p)
    for names,fn in [(("02 Tie rod cross","02 Tie rod straight","02 Tie rod split sleeve","02 Tie rod clamp","02 Tie rod pinch"),move(a,b,x,y)),
                     (("05 Drag link relay tube","05 Drag link end forging","05 Drag link split sleeve","05 Drag link clamp","05 Drag link pinch"),move(d,p,transform(d),q))]:
        for n in find(names):
            h=hits(tree(n,fn),targets)
            if h:clashes[n]=h
    if clashes:out["steer_contacts"][sec]=clashes
out["lever_contacts"]={}
for which,diam in [("Front",28),("Rear",25)]:
    prefix=which[0]+" "
    targets={n:tree(n) for n in find((prefix,"09 Panhard","LH aft ","RH aft ")) if not objects[n].users_collection[0].name.startswith(("01 |","03 |"))}
    n=which+" stabilizer "+str(diam)+"mm bar"
    d=P[which.lower()+" sway LH","D-bushing center"]
    for row in rows:
        if row["axle"]!=which or (row["sector"] and float(row["sector"])):continue
        def swing(v):
            f=max(0,min(1,.5+v.x/600))
            return rot(d,'X',f*float(row['LH_lever'])+(1-f)*float(row['RH_lever']))(v)
        bt=tree(n,swing)
        h=hits(bt,targets)
        for k in h:
            i,j=bt.overlap(targets[k])[0]
            print("contact",row["heave"],k,swing(points(n)[objects[n].data.polygons[i].vertices[0]]))
        if h:out["lever_contacts"][which+" "+row["heave"]+" "+row["roll"]]=h
out["scope"]="Static steering sweep versus axle, stabilizer, track rod, coils, shocks, arms. Rotating bars versus axle-fixed parts only. No tires, moving shock envelopes or combined motions."
(root/"validation/screen.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out)[:1300])
assert not out["steer_contacts"] and not out["lever_contacts"]
