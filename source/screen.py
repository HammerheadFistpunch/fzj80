"""Blender mesh checks on Complete 10. Use after kinematics.py."""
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
    assert abs(out[s]['caster']-3)<.01 and abs(out[s]['sai']-13)<.01
    assert (v.x<0)==(s=='LH') and v.z>0
    assert abs((a-b).length-736.6)<.01 and abs((a-f).length-185.7375)<.01
    for k,val in zip(("forward","aft","frame"),(f,a,b)):
        assert (P['front radius arm',s+' '+k]-val).length<.01
# Measure the centers of the tilted faces; rim edges include a camber contribution.
for ax in ("F","R"):
    faces=[]
    for sign,side in ((1,'LH'),(-1,'RH')):
        vs=points(ax+" "+side+" WMS")
        normal=V((sign,0,0))
        if ax=="F":
            normal=Matrix.Rotation(math.radians(-sign*.1),3,'Z')@Matrix.Rotation(math.radians(sign),3,'Y')@normal
        end=max(v.dot(normal) for v in vs)
        rim=[v for v in vs if end-v.dot(normal)<.01]
        face=sum(rim,V())/len(rim)
        assert (face-P['front' if ax=='F' else 'rear',side+' WMS']).length<.02,(ax,side,face)
        faces.append(face)
    out[ax+"_wms"]=(faces[0]-faces[1]).length
out["tie_axis_max_mm"]=max(abs(center(n).z-102) for n in find(("02 Tie rod cross tube","02 Tie rod straight forged end")))
assert out["tie_axis_max_mm"]<.01
rows=list(csv.DictReader((root/"validation/kinematics.csv").open()))
# Evaluate the actual baked assembly, including stepped arms, nuts, studs, shock mount and clamps.
# Evaluate both sides of the actual saved swivel. A zero-steer check suffices for
# parts on one rigid carrier. Check stationary axle parts at every steering pose.
def swivel_check(side):
    prefix="F "+side+" "
    bearing="08 "+side+" knuckle "
    sign=1 if side=="LH" else -1
    lo,hi=[center(bearing+end+" outer race") for end in ("lower","upper")]
    c=(lo+hi)/2
    k=(hi-lo).normalized()
    felt=prefix+"felt wiper"
    ret=prefix+"swivel retainer"
    shell=prefix+"knuckle casting"
    seal_parts=[felt,ret]+find(prefix+"wiper screw")
    assert len(seal_parts)==18
    attached=find((bearing,prefix+"upper trunnion",prefix+"lower trunnion",
                   prefix+"upper journal",prefix+"lower journal",prefix+"stop",prefix+"adjuster"))
    fixed=find((prefix+"swivel neck",prefix+"swivel ball",bearing+"upper outer race",bearing+"lower outer race"))
    assert len(fixed)==4
    moving_hardware={n:tree(n) for n in attached if n not in fixed}
    for n in seal_parts:
        h=hits(tree(n),moving_hardware)
        assert not h,(n,h)
    targets={n:tree(n) for n in fixed}
    axis=(c-center(felt)).normalized()
    assert abs(k.dot(axis))<.0001
    v=[p-c for p in points(felt)]
    track=[i for i,p in enumerate(v) if p.length<74.1]
    assert len(track)==640
    middle=[v[i] for i in track if abs(v[i].dot(axis)+26)<.01]
    assert len(middle)==128
    top=max(middle,key=lambda p:p.z)
    bottom=min(middle,key=lambda p:p.z)
    extra=sign*(bottom.x-top.x)
    assert extra>30
    info=dict(tilt_deg=math.degrees(math.asin(axis.z)),lower_exposure_delta_mm=extra,
              min_axial_mm=0,max_axial_mm=0,frames=0)
    def check(frame):
        for n in seal_parts+[shell]:
            h=hits(tree(n),targets)
            assert not h,(frame,n,h)
        vertices=points(felt)
        lip=[vertices[i]-c for i in track]
        assert max(abs(p.length-74.04) for p in lip)<.005
        limits=[sign*p.x for p in lip]
        info['min_axial_mm']=min(info['min_axial_mm'],min(limits))
        info['max_axial_mm']=max(info['max_axial_mm'],max(limits))
        assert min(limits)>-65 and max(limits)<44
        info['frames']+=1
    return info,check

# Distance from the saved tie tube to stationary third-member surfaces.
def third_member_check():
    def surface(names,transform=None):
        vertices=[]; faces=[]
        for name in names:
            offset=len(vertices)
            vertices.extend(map(transform,points(name)) if transform else points(name))
            faces.extend(tuple(offset+j for j in p.vertices) for p in objects[name].data.polygons)
        assert faces
        return BVHTree.FromPolygons(vertices,faces)
    for ax,sign,projection in [('F',1,272),('R',-1,257)]:
        axis=(center(ax+' Pinion nut')-center(ax+' Pinion seal')).normalized()
        c=P[ax,'Carrier center']
        normal=V((0,-axis.z*sign,axis.y*sign))
        flange=center(ax+' Propeller flange')+axis*6
        assert (flange-P[ax,'Companion flange face']).length<.02,(ax,flange)
        assert abs((flange-c).dot(normal)-sign*50)<.02
        assert abs((flange-c).dot(axis)-projection)<.02
        assert len(find(ax+' Pressed shoulder web'))==4
        assert len(find(ax+' Shoulder fillet weld'))==16
    targets={
        'casting':surface(find(('F Carrier ','F Cast pinion','F seal lip','F Pinion seal',
                                'F Companion','F flange fillet','F Differential flange','F Locker pedestal'))),
        'flange':surface(find(('F Propeller flange','F Pinion nut'))),
        'locker':surface([n for n,o in objects.items() if o.users_collection[0].name.startswith('Front | E-locker')])}
    # Point-to-surface distance changes by at most the length travelled.
    # Bound the centerline minimum within 0.01 mm, then subtract the tube radius.
    def measure(t,origin,unit,length):
        def dist(x):
            return t.find_nearest(origin+unit*x)[3]
        best=min(dist(0),dist(length))
        stack=[(0,length)]
        while stack:
            a,b=stack.pop()
            mid=(a+b)/2
            v=dist(mid)
            best=min(best,v)
            if v-(b-a)/2 < best-.01:
                stack.extend(((a,mid),(mid,b)))
        return best-15
    # Same saddle shifts and lever interpolation as the suspension screen.
    # Transform each bar back into axle coordinates to combine with all 141
    # steering poses. Include the forged eyes and necks at both ends.
    bar_states={}
    pivot=P['front sway LH','D-bushing center']
    C=(P['front','LH WMS']+P['front','RH WMS'])/2
    for row in rows:
        if row['axle']!='Front' or float(row['sector']):continue
        R=Matrix([[float(row[f'r{i}{j}']) for j in range(3)] for i in range(3)])
        delta=V([float(row[k]) for k in ('dx','dy','heave')])
        shifts={side:V([float(row[side+'_saddle_d'+k]) for k in 'xyz']) for side in ('LH','RH')}
        def relative(v):
            f=max(0,min(1,.5+v.x/(2*pivot.x)))
            w=rot(pivot,'X',f*float(row['LH_lever'])+(1-f)*float(row['RH_lever']))(v)
            w+=shifts['LH']*f+shifts['RH']*(1-f)
            return C+R.transposed()@(w-C-delta)
        state=(float(row['heave']),float(row['roll']))
        parts=find(('Front stabilizer 28mm bar','Front stabilizer forged tip','Front stabilizer forged neck'))
        assert len(parts)==5
        bar_states[state]=surface(parts,relative)
    assert len(bar_states)==12
    def check(frame):
        ends=points('02 Tie rod cross tube')
        assert len(ends)==128
        a,b=[sum(r,V())/64 for r in (ends[:64],ends[64:])]
        assert max(abs((p-c).length-15) for c,r in [(a,ends[:64]),(b,ends[64:])] for p in r)<.01
        return [frame]+[measure(t,a,(b-a).normalized(),(b-a).length) for t in targets.values()]
    return check,bar_states,measure

def steering_validation():
    poses=[r for r in rows if r["sector"] and float(r["roll"])==float(r["heave"])==0]
    assert len(poses)==141
    targets={n:tree(n) for n in find(("F ","09 Panhard","01 Panhard","Front stabilizer","Front LH shock","Front RH shock","07 Coil","LH | forged","RH | forged","LH aft ","RH aft ","LH forward ","RH forward ","LH tall formed","RH tall formed","LH pressed box","RH pressed box","03 Steering gear","B_LHD")) if "steering_group" not in objects[n] and "swivel ball" not in n}
    moving=[n for n in objects if "steering_group" in objects[n] and n.startswith(("08 LH knuckle swept","08 RH knuckle swept","08 RH knuckle relay","02 Tie rod","04 Pitman","05 Drag link","06 Steering damper","08 RH knuckle front","08 RH knuckle rear","08 LH knuckle rear","F LH caliper","F RH caliper","F LH splash","F RH splash","F RH rotor cheek","F LH rotor cheek","F LH stop","F RH stop"))]
    collisions={};errors=[];heights=[];stroke=[]
    arms={}
    for state in rows:
        if state["axle"]!="Front" or float(state["sector"]):continue
        R=Matrix([[float(state[f"r{i}{j}"]) for j in range(3)] for i in range(3)])
        C=V((0,-1693.2,94))
        offset=V([float(state[key]) for key in ("dx","dy","heave")])
        for side in ("LH","RH"):
            a,b=[P["front radius arm",side+" "+n] for n in ("frame","aft")]
            move_arm=move(a,b,a,C+offset+R@(b-C))
            arms[(side,state['heave'],state['roll'])]=tree(side+" | forged leading arm",lambda x:C+R.transposed()@(move_arm(x)-C-offset))
    tieparts=[n for n in moving if n.startswith("02 Tie rod")]
    assert len(arms)==24 and '02 Tie rod cross tube' in tieparts
    arm_hits=[]
    path=[]
    def loc(key,point):return bpy.data.objects["Motion | "+key].matrix_world@(point*.001)*1000
    bpy.context.scene.frame_set(71)
    measure_gap,bars,measure=third_member_check()
    bar_gaps=[]
    gaps=[]
    swivels={side:swivel_check(side) for side in ('LH','RH')}
    out['swivel']={side:info for side,(info,_) in swivels.items()}
    for frame,row in enumerate(poses,1):
        bpy.context.scene.frame_set(frame)
        for _,check in swivels.values():check(frame)
        gaps.append(measure_gap(frame))
        tube=points('02 Tie rod cross tube')
        start,end=[sum(r,V())/64 for r in (tube[:64],tube[64:])]
        for state,target in bars.items():
            gap=measure(target,start,(end-start).normalized(),(end-start).length)
            bar_gaps.append((gap,frame,*state))
        l,r=[loc(s,P["02 Tie rod",s+" ball center"]) for s in ("LH","RH")]
        d=loc("RH",P["05 Drag link","RH relay ball center"])
        pit=loc("Pitman",P["05 Drag link","pitman ball center"])
        errors.extend([abs((l-r).length-1233),abs((pit-d).length-1090)])
        for key,group,point,x in [
            ('Tie','02 Tie rod','LH ball center',l),('Tie','02 Tie rod','RH ball center',r),
            ('Relay','05 Drag link','RH relay ball center',d),('Relay','05 Drag link','pitman ball center',pit)]:
            errors.append((loc(key,P[group,point])-x).length)
        m=loc("Relay",P["06 Steering damper","moving damper"])
        stroke.append((m-P["06 Steering damper","fixed damper"]).length)
        errors.append((center("06 Steering damper moving eye")-m).length)
        mid=(l+r)/2
        heights.append(mid.z)
        path.append((frame,row["LH_steer"],row["RH_steer"],row["sector"],*l,*r,*mid))
        for n in moving:
            t=tree(n)
            h=hits(t,targets)
            if n in tieparts:
                for state,target in bars.items():
                    assert not t.overlap(target),(frame,n,state)
                for state,arm in arms.items():
                    if t.overlap(arm):arm_hits.append([frame,n,*state])
            for part in h:
                collisions.setdefault(n+" / "+part,[]).append(frame)
    bpy.context.scene.frame_set(71)
    def summary(data):
        gap,frame,heave,roll=min(data)
        return dict(gap_mm=round(gap,3),frame=frame,heave_mm=heave,roll_deg=roll)
    out['front_bar_to_tie'] = dict(poses=len(bar_gaps),minimum=summary(bar_gaps),
        ride=summary(g for g in bar_gaps if g[2:]==(0,0)),straight=summary(g for g in bar_gaps if g[1:]==(71,0,0)))
    print(out['front_bar_to_tie'],flush=True)
    assert len(bar_gaps)==1692 and min(bar_gaps)[0]>.01
    out['tie_to_third_member_mm']={}
    with (root/'validation/third_member_clearance_mm.csv').open('w',newline='') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow(['frame','casting','flange','locker'])
        writer.writerows([row[0]]+[round(v,3) for v in row[1:]] for row in gaps)
    for j,name in enumerate(('casting','flange','locker'),1):
        minimum,frame=min((row[j],row[0]) for row in gaps)
        assert minimum>.01,(name,frame,minimum)
        out['tie_to_third_member_mm'][name]=dict(minimum=round(minimum,3),frame=frame,center=round(gaps[70][j],3))
    out['steer_contacts']={pair:dict(count=len(fi),first=min(fi),last=max(fi)) for pair,fi in collisions.items()}
    out['tie_arm_combined_tests']=dict(poses=len(poses)*len(arms)//2,contacts=arm_hits)
    assert not arm_hits,arm_hits[:3]
    out['sweep']=dict(frames=len(poses),closure_max_mm=max(errors),mid_height_mm=[min(heights),max(heights)],damper_span_mm=[min(stroke),max(stroke)])
    print(out['sweep'],out['steer_contacts'],flush=True)
    assert max(errors)<.02
    with (root/"validation/tie_path_mm.csv").open("w",newline="") as fp:
        writer=csv.writer(fp)
        writer.writerow(["frame","LH_deg","RH_deg","sector_deg"]+[n+"_"+c for n in ("LH","RH","mid") for c in "xyz"])
        writer.writerows(path)
steering_validation()
out["rear_lower_span_mm"]={}
for s in ("LH","RH"):
    k="Rear "+s+" lower link"
    a,b=[P[k,i] for i in ("Frame","Axle")]
    for end,p in [("Axle",b),("Frame",a)]:
        assert (center(k+" "+end+" inner sleeve")-p).length<.01
    assert (center(k+" tube")-(a+b)/2).length<.05
    out["rear_lower_span_mm"][s]=(a-b).length
# The aft hole exists on the LH outer web. Mirror its station to RH.
rim=[v for v in points("LH pressed box rail") if v.x>590 and
     abs(math.hypot(v.y-803.4177,v.z-312.5123)-9.35)<.1]
assert len(rim)>=32
station=(min(v.y for v in rim)+max(v.y for v in rim))/2
out["rear_stud_station_mm"]=station
out["rear_link_span_mm"]={}
for side,suffix in [("RH",""),("LH",".001")]:
    key="rear sway "+side
    q,e=P[key,"frame stud"],P[key,"bar end eye"]
    assert abs(q.y-station)<.01 and (q-e).cross(V((0,0,1))).length<.01
    assert (center("Rear stabilizer lower link sleeve"+suffix)-e).length<.01
    stem=center("Rear stabilizer end link"+suffix)
    assert math.hypot(stem.x-q.x,stem.y-q.y)<.01
    assert not find(side+" rear stabilizer |")
    rail=tree(side+" pressed box rail")
    bracket="Rear stabilizer "+side
    pads=find(bracket+" rail pad")
    assert len(pads)==2 and all(rail.overlap(tree(n)) for n in pads)
    shelf=tree(bracket+" stud shelf")
    feet={n:tree(n) for n in find(bracket+" bracket foot")}
    webs=find(bracket+" folded bracket web")
    assert len(webs)==2 and all(shelf.overlap(tree(n)) and len(hits(tree(n),feet))==2 for n in webs)
    out["rear_link_span_mm"][side]=(q-e).length
out["rear_bar_lowest_z_mm"]=min(v.z for v in points("Rear stabilizer 25mm bar"))
# Estimate the tube-to-hardware gap at the passage. Reconstruct the tube
# centerline from its 24-vertex rings, then sample every mm and 0.25 degree.
vs=points("Rear stabilizer 25mm bar")
assert len(vs)%24==0
line=[sum(vs[i:i+24],V())/24 for i in range(0,len(vs),24)]
out["rear_passage_gap_mm"]={}
for sign,side in ((1,"LH"),(-1,"RH")):
    samples=[]
    for a,b in zip(line,line[1:]):
        if a.x*sign<500:continue
        count=math.ceil((b-a).length)
        samples.extend(a.lerp(b,t/count) for t in range(count))
    angles=[float(row[side+"_lever"]) for row in rows if row["axle"]=="Rear"]
    d=P["rear sway "+side,"D-bushing center"]
    targets={n:tree(n) for n in find(("R "+side+" shock box","R "+side+" lower arm",
             "Rear "+side+" lower link Axle head","R Pressed shell","R "+side+" sway saddle"))}
    distance=100
    for j in range(math.ceil((max(angles)-min(angles))*4)+1):
        deg=min(max(angles),min(angles)+j*.25)
        swing=rot(d,"X",deg)
        for p in samples:
            q=swing(p)
            for n,t in targets.items():
                r=t.find_nearest(q,distance)[3]
                if r is not None and r<distance:
                    distance=r
                    closest=dict(gap=round(distance-12.5,3),part=n,lever_deg=deg)
    assert distance>12.5
    out["rear_passage_gap_mm"][side]=closest
out["lever_contacts"]={}
out["front_pinion_gap_mm"]={}
out["front_arm_gap_mm"]={}
out["front_hanger_length_mm"]={}
for side,suffix in (("LH",".001"),("RH","")):
    k="front sway "+side
    p=P[k,"bar end eye"]
    assert (center("Front stabilizer eye sleeve"+suffix)-p).length<.01
    assert not find("Front stabilizer axle end link")
    q=P[k,"frame ball center"]
    out["front_hanger_length_mm"][side]=(P[k,"D-bushing center"]-q).length
    # Confirm the bar pin center against both cheeks of the axle clevis.
    rim=[v for v in points("F "+side+" welded sway clevis") if abs(math.hypot(v.y-p.y,v.z-p.z)-6.95)<.1]
    assert len(rim)>=32 and min(v.x for v in rim)<p.x<max(v.x for v in rim)

for which,diam in [("Front",28),("Rear",25)]:
    front=which=="Front"
    prefix=which[0]+" "
    axles={n:tree(n) for n in find((prefix,"09 Panhard","LH aft ","RH aft ","Rear LH lower link Axle","Rear RH lower link Axle")) if not objects[n].users_collection[0].name.startswith(("01 |","03 |"))}
    frame={n:tree(n) for n,o in objects.items() if o.users_collection[0].name.startswith(("01 | Boxed","02 | Welded","03 | Body","05 | Spring","06 | Ancillary"))}
    bar=which+" stabilizer "+str(diam)+"mm bar"
    d=P[which.lower()+" sway LH","D-bushing center"]
    C=(P[which.lower(),"LH WMS"]+P[which.lower(),"RH WMS"])/2
    for row in rows:
        if row["axle"]!=which or (row["sector"] and float(row["sector"])):continue
        R=Matrix([[float(row[f"r{i}{j}"]) for j in range(3)] for i in range(3)])
        delta=V([float(row[k]) for k in ("dx","dy","heave")])
        def pose(v):return C+delta+R@(v-C)
        def local(v):return C+R.transposed()@(v-C-delta)
        def swing(v):
            f=max(0,min(1,.5+v.x/(2*d.x)))
            w=rot(d,'X',f*float(row['LH_lever'])+(1-f)*float(row['RH_lever']))(v)
            if front:
                w+=shifts["LH"]*f+shifts["RH"]*(1-f)
            return w
        # Front saddles swing about the two fixed ball centers. The rear
        # bearing axis stays fixed to its housing.
        if front:
            shifts={s:V([float(row[s+"_saddle_d"+k]) for k in "xyz"]) for s in ("LH","RH")}
            flange=pose(center("F Propeller flange"))
            direction=(pose(center("F Pinion nut"))-pose(center("F Pinion seal"))).normalized()
            # Round the 54 mm modeled flange radius up to 55 mm as an envelope around the extended
            # pinion axis. A shaft to an actual transfer output may differ.
            vs=points(bar)
            assert len(vs)%32==0
            centers=[swing(sum(vs[i:i+32],V())/32) for i in range(0,len(vs),32)]
            dist=1e6
            for a,b in zip(centers,centers[1:]):
                u=a-flange
                v=b-a
                uu=u-direction*u.dot(direction)
                vv=v-direction*v.dot(direction)
                t=max(0,min(1,-uu.dot(vv)/max(vv.length_squared,1.e-9)))
                if (u+v*t).dot(direction)>0:
                    dist=min(dist,(uu+vv*t).length)
                # At the pinion's lateral station the bar must pass below it.
                if min(a.x,b.x)<=flange.x<=max(a.x,b.x) and abs(v.x)>.001:
                    p=a.lerp(b,(flange.x-a.x)/v.x)
                    axis_z=flange.z+(p.y-flange.y)*direction.z/direction.y
                    assert p.z<axis_z
            out["front_pinion_gap_mm"][row["heave"]+" "+row["roll"]]=round(dist-55-14,3)
        world=swing if front else lambda v:pose(swing(v))
        rel=(lambda v:local(swing(v))) if front else swing
        bt=tree(bar,world)
        h=hits(tree(bar,rel),axles)+hits(bt,frame)
        for side in ("LH","RH"):
            shock=which+" "+side+" shock"
            lo,hi=P[shock,"lower"],P[shock,"upper"]
            x=pose(lo)
            key=which.lower()+" sway "+side
            eye=P[key,"bar end eye"]
            prefix=which+" stabilizer "
            suffix="" if side=="RH" else ".001"
            hardware=[tree(prefix+"forged tip"+suffix,world)]
            if front:
                assert (world(eye)-pose(eye)).length<.01
                hardware.append(tree(prefix+"forged neck"+suffix,world))
                arm="front radius arm"
                a,b=P[arm,side+" frame"],P[arm,side+" aft"]
                moving={n:tree(n,move(a,b,a,pose(b))) for n in find(side+" | forged leading arm")}
                h+=hits(bt,moving)
                # Measure the round bar separately from the flattened blades.
                arm_tree=next(iter(moving.values()))
                gap=1000
                for pa,pb in zip(centers,centers[1:]):
                    if abs(pa.x)<290 or (pa.x>0)!=(side=="LH"):continue
                    steps=max(1,math.ceil((pb-pa).length))
                    for j in range(steps+1):
                        gap=min(gap,arm_tree.find_nearest(pa.lerp(pb,j/steps))[3]-14)
                out["front_arm_gap_mm"][side+" "+row["heave"]+" "+row["roll"]]=round(gap,3)
                ball=P[key,"frame ball center"]
                saddle=P[key,"D-bushing center"]
                hanger=move(ball,saddle,ball,saddle+shifts[side])
                for name in ("hanger foot","ball hanger link","formed clamp","spherical socket"):
                    part=tree(prefix+name+suffix,hanger)
                    h+=hits(part,moving)+hits(part,frame)
                for item in hardware:h+=hits(item,moving)
                for part in ("forged neck","forged tip"):
                    h+=hits(tree(prefix+part+suffix,rel),axles)
            else:
                pin=P[key,"frame stud"]
                joint=move(pin,eye,pin,world(eye))
                for name in ("end link","lower link eye","lower pin bolt"):
                    hardware.append(tree(prefix+name+suffix,joint))
            for part,fn in [(" reservoir",move(lo,hi,x,hi)),(" dust shield",move(hi,lo,hi,x))]:
                damper={n:tree(n,fn) for n in find(shock+part)}
                h+=hits(bt,damper)
                for item in hardware:
                    h+=["link vs "+n for n in hits(item,damper)]
            if not front:
                arm="Rear "+side+" lower link"
                a,b=P[arm,"Frame"],P[arm,"Axle"]
                lower={n:tree(n,move(a,b,a,pose(b))) for n in find((arm+" tube",arm+" weld"))}
                h+=hits(bt,lower)
                for item in hardware:
                    h+=["link vs "+n for n in hits(item,lower)]
        if h:out["lever_contacts"][which+" "+row["heave"]+" "+row["roll"]]=sorted(set(h))
out["scope"]="Steering checked at 141 ride-height poses. Third member trial at 272 mm front and 257 mm rear projection. Front stabilizer arms checked against tie rod meshes in the same 12 states per frame. Tie rod versus both radius arm bodies in 12 approximate suspension states per frame. Front gap uses a 110 mm diameter envelope projected from the pinion. Bar tubes versus axle hardware, frame members, moving damper cans and shields, and rear lower links. Selected link and tip parts versus moving shock bodies and rear lower link tubes and welds. Independent poses only. No tires, springs in motion or full hardware sweep."
(root/"validation/screen.json").write_bytes((json.dumps(out,indent=2)+"\n").encode())
assert not out["steer_contacts"],out["steer_contacts"]
assert min(out["front_pinion_gap_mm"].values())>0 and min(out["front_arm_gap_mm"].values())>0
assert not out["lever_contacts"]

