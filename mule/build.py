"""Build the standalone J80 suspension test rig. No game files are inputs."""
import csv, json, math, sys
from itertools import combinations
from pathlib import Path
from collections import defaultdict
import numpy as np
from numpy.linalg import norm
from scipy.spatial import ConvexHull

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'source'))
from kinematics import P, SHOCKS, SIDES, X, Y, Z, unit, spin
ID="hhfp_j80_mule"
OUT=ROOT/'build/sandbox/current/vehicles'/ID
OUT.mkdir(parents=True,exist_ok=True)
cfg=json.loads((HERE/'calibration.json').read_text())
offset=np.array([0,268.2,311.0])
pos={}
mass={}
groups=defaultdict(list)
collide=set()
edge={}
tris=[]
tors=[]
hyd=[]
wheels=[]
parts=[]
tags=defaultdict(list)
def node(n,p,g,w=2.65,contact=False):
    assert n not in pos,n
    pos[n]=np.asarray(p,dtype=float)
    mass[n]=w
    groups[g].append(n)
    if contact:collide.add(n)
    return n
def beam(a,b,k=4000000,c=110,**opts):
    key=tuple(sorted((a,b)))
    assert a!=b and norm(pos[a]-pos[b])>8,(a,b)
    if key in edge:
        assert not opts and edge[key]["beamType"]=="|NORMAL",key
        return
    if k>=2000000 and not opts:
        k,c=round(k*.43),round(c*.54)
    edge[key]=dict(beamSpring=k,beamDamp=c,beamType="|NORMAL")|opts
def cage(ns,k=4000000,c=110):
    for a,b in combinations(ns,2):beam(a,b,k,c)
def torsion(a,b,c,d,k,h,name):
    tors.append([a,b,c,d,dict(spring=k,damp=h,deform="FLT_MAX",strength="FLT_MAX",name=name)])
def bounded(a,b,k,c,short,long,zone,limit,ld,**extra):
    beam(a,b,k,c,beamType="|BOUNDED",shortBoundRange=short*.001,longBoundRange=long*.001,
         boundZone=zone,beamLimitSpring=limit,beamLimitDamp=ld,**extra)
def hull(ns):
    points=np.array([pos[x] for x in ns])
    if len(ns)<4:return
    H=ConvexHull(points)
    for (a,b,c),eq in zip(H.simplices,H.equations):
        if np.dot(np.cross(points[b]-points[a],points[c]-points[a]),eq[:3])<0:b,c=c,b
        tris.append([ns[a],ns[b],ns[c]])
def skin(r,s):
    for i in range(len(r)):
        j=(i+1)%len(r)
        tris.extend([[r[i],s[i],s[j]],[r[i],s[j],r[j]]])
def support(n,base,stiff=4200000,damp=125,count=5):
    # Select nearby supports spanning all directions, not just nearest points.
    cand=sorted([b for b in base if norm(pos[b]-pos[n])>25],key=lambda b:norm(pos[b]-pos[n]))[:18]
    A=.04*np.eye(3)
    for _ in range(count):
        inv=np.linalg.inv(A)
        def merit(b):
            v=pos[b]-pos[n]
            return (unit(v)@inv@unit(v))/(1+norm(v)/300)
        best=max(cand,key=merit)
        cand.remove(best)
        v=unit(pos[best]-pos[n])
        A+=np.outer(v,v)
        beam(n,best,stiff,damp)
def attach(n,p,g,w=2.65,contact=False):
    a=node(n,p,g,w,contact)
    support(a,bases[g],5600000 if g=='body' else 3700000,145 if g=='body' else 105)
    return a

# Opposing rail chords, deep crossmember bracing, and section collision strips.
rails=json.loads((HERE/'rails.json').read_text())
stations=[]
for i,(y,l,h,z,t) in enumerate(rails):
    x=(l+h)/2
    ring=[node(f'f{i}{j}',(u,y,v),'body',7,True) for j,(u,v) in enumerate([(x,z),(-x,z),(-x,t),(x,t)])]
    cage(ring,12500000,320)
    if stations:
        prev=stations[-1]
        for j,a in enumerate(ring):
            for k,b in enumerate(prev):
                beam(a,b,14500000 if j==k else 7600000,270)
        for j,k in [(0,3),(2,1)]:
            tris.extend([[prev[j],ring[j],ring[k]],[prev[j],ring[k],prev[k]]])
        if i in [1,12,14]:
            tris.extend([[prev[0],ring[1],ring[0]],[prev[0],prev[1],ring[1]]])
    stations.append(ring)
bases={'body':list(groups['body'])}
for k,p in [('origin',(0,-170,216)),('back',(0,435,216)),('up',(0,-170,386))]:
    attach(k,p,'body',5)
attach('left',(400,-170,216),'body',5)
# Load surrogate at OEM body mount stations. Keep the ballast off the collision skin.
with (ROOT/'data/historical/rev12/J80_Frame_Hardpoints_1995-1997.csv').open(encoding='utf-8-sig') as fp:
    for r in csv.DictReader(fp):
        key=r['point_id']
        if key.upper() in 'ADFHKL':
            p=np.array([float(r[k]) for k in ('x_mm_left_positive','y_mm_rear_positive','z_mm_reference')])
            contact=attach('pad'+key,p,'body',3,True)
            index=min(range(len(rails)),key=lambda i:abs(rails[i][0]-p[1]))
            j=3 if p[0]>0 else 2
            tris.append([contact,stations[max(index-1,0)][j],stations[min(index+1,16)][j]])
            attach('load'+key,p+Z*cfg['ballast_height_mm'],'body',cfg['ballast_kg_per_side'][key.upper()])
# Dropped transmission cradle and continuous rear termination.
for name,y1,y2,z1,z2,half in [('trans',-725,-525,73,137,344),('tail',2182,2283,237,357,600)]:
    cross=[]
    for i,x in enumerate([-half,0,half]):
        ring=[attach(name+str(i)+str(j),(x,y,z),'body',3.1,True) for j,(y,z) in
              enumerate([(y1,z1),(y1,z2),(y2,z2),(y2,z1)])]
        cage(ring)
        if cross:
            skin(cross,ring)
            for j in range(4):
                beam(cross[j],ring[j])
                beam(cross[j],ring[(j+1)%4])
        cross=ring
for prefix,which in [('F','front'),('R','rear')]:
    y=P[which,'LH WMS'][1]
    rings=[]
    for i,x in enumerate([-610,-405,-175,80,392,610]):
        ring=[node(f'{prefix}a{i}{j}',(x,y+dy,94+dz),prefix,3.25,True)
              for j,(dy,dz) in enumerate([(-58,-44),(-41,53),(45,53),(58,-44)])]
        cage(ring,5400000,125)
        if rings:
            for j,a in enumerate(ring):
                for k,b in enumerate(rings[-1]):
                    if (j-k)%4!=2:beam(a,b,5200000,135)
            skin(rings[-1],ring)
        rings.append(ring)
    bases[prefix]=list(groups[prefix])
    center=P[prefix,'Carrier center']
    sign=1 if prefix=='F' else -1
    pumpkin=[attach(prefix+'diff'+str(i),p,prefix,4,True) for i,p in enumerate([
        center-Z*148,center+Z*140,center-X*132,center+X*132,
        center-Y*sign*140,P[prefix,'Companion flange face']])]
    hull(pumpkin)
    for a in pumpkin:
        for b in pumpkin:
            if a<b and norm(pos[a]-pos[b])<250:beam(a,b,2900000,95)
    bases[prefix]+=pumpkin

def bushing(g,tag,host,c,axis,half,radial):
    # Host sleeve and link eye are distinct. A pair of outer nodes sees
    # radial rubber in both planes and lateral thrust along the bolt.
    u=unit(axis)
    v=unit(np.cross(u,radial))
    w=unit(np.cross(v,u))
    anchors=[attach(tag+'s'+str(i),c+q,host,2.35) for i,q in enumerate(
             [u*(half+30),-u*(half+30),v*52,-v*52,w*52,-w*52])]
    eye=[]
    for j,sg in enumerate((1,-1)):
        n=node(tag+'e'+str(j),c+sg*half*u,g,2.2,True)
        eye.append(n)
        for i,a in enumerate(anchors):
            if i<2 and i!=j:continue
            play=cfg['rubber']['axial_mm' if i<2 else 'radial_mm']
            bounded(n,a,cfg['rubber']['axial_N_m' if i<2 else 'radial_N_m'],80,
                    play,play,.002,2300000,190)
    beam(*eye,3800000,90)
    tags['bushes'].append([tag,host,anchors,eye])
    return eye,anchors[4]

def link(g,pivots,axis,halves,down):
    ns=[]
    for i,(host,p) in enumerate(pivots):
        direction=pivots[-1][1]-pivots[0][1]
        eye,anchor=bushing(g,g+str(i),host,p,axis[i],halves[i],direction)
        ns+=eye
        tags[g].append((eye,anchor))
    center=(pivots[0][1]+pivots[-1][1])/2
    web=node(g+'w',center+down,g,2.65,True)
    top=node(g+'t',center-down*.35,g,2.65,True)
    ns+=[web,top]
    cage(ns,4550000,110)
    hull(ns)
    for i,(eye,anchor) in enumerate(tags[g]):
        torsion(anchor,*eye,web,cfg['rubber']['torsion_Nm_rad'],3.5,g+'twist'+str(i))

for s in SIDES:
    ra=[P['front radius arm',s+' '+k] for k in ('forward','aft','frame')]
    link('rad'+s,list(zip(['F','F','body'],ra)),[X]*3,[19,19,24],-Z*55)
    for k in ('lower','upper'):
        label='Rear '+s+' '+k+' link'
        link(k+s,[('R',P[label,'Axle']),('body',P[label,'Frame'])],[X,X],[20,20],-Z*34)
link('panF',[('F',P['01 Panhard','RH axle']),('body',P['01 Panhard','LH chassis'])],
     [spin(X,4)@Y,Y],[19,19],-Y*66+Z*62)
link('panR',[('R',P['Rear panhard','Axle']),('body',P['Rear panhard','Frame'])],
     [spin(X,-4)@Y,Y],[19,19],Z*28)
for which in ['Front','Rear']:
    ax=which[0]
    c=cfg[which]
    levers=[]
    for i,s in enumerate(SIDES):
        sign=1-2*i
        key=ax+s
        b,t=([P['07 Coil '+s,k+' '+s] for k in ['bottom','upper']] if ax=='F' else
             [P['Rear '+s+' coil',k+' seat'] for k in ['lower','upper']])
        n=attach(key+'spring',b,ax,3)
        u=attach(key+'tower',t,'body',4,True)
        # Unilateral spring goes slack beyond the original free height.
        free=c['free_mm'][i]
        beam(n,u,round(c['rate_lb_in']*175.126835,3),38,beamType='|ANISOTROPIC',
             springExpansion=0,dampExpansion=0,beamPrecompression=free/norm(t-b),beamPrecompressionTime=.18)
        groups[key+'coil']+=[n,u]
        label=which+' '+s+' shock'
        sh=SHOCKS[label]
        a=attach(key+'shock',P[label,'lower'],ax,3.4,True)
        d=attach(key+'cap',P[label,'upper'],'body',4.3,True)
        cushion=cfg['internal_cushion_mm']
        bounded(a,d,0,c['compression'],sh['compression_left_mm']-cushion,sh['extension_left_mm']-cushion,
                cushion/1000,550000,4900,beamDampRebound=c['rebound'],beamDampFast=c['fast_compression'],
                beamDampReboundFast=c['fast_rebound'],beamDampVelocitySplit=c['knee_m_s'],
                dampCutoffHz=450,name='shock_'+key)
        # Contact patch and strike pad. The rubber progressively engages in compression.
        q=np.array([sign*488,-1704,166] if ax=='F' else [sign*561.616,1183,126])
        r=np.array([sign*488,-1665,411] if ax=='F' else [sign*561.616,1183,280])
        f=attach(key+'strike',q,ax,2.8)
        g=attach(key+'stop',r,'body',3.4)
        bounded(f,g,0,0,c['gap_mm'],2e3,c['stop_zone_m'],c['stop_N_m'],4000,beamLimitDampRebound=1200)
        # End lever rotates about the two axle-mounted D bushings.
        bar=which.lower()+' sway '+s
        p=attach(key+'d',P[bar,'D-bushing center'],ax,3)
        e=node(key+'tip',P[bar,'bar end eye'],ax+'bar',2.65,True)
        j=attach(key+'stud',P[bar,'frame end-link eye' if ax=='F' else 'frame stud'],'body',3)
        bounded(e,j,1150000,190,4,4,.002,2600000,420)
        # Tie the three frame pickups into the same formed tower and the axle
        # pickups into their common saddle. Do not bridge the sprung/unsprung gap.
        for assembly in [[u,d,g,j],[n,a,f,p]]:
            for left,right in combinations(assembly,2):
                if norm(pos[left]-pos[right])>20:
                    beam(left,right,3550000,100)
        if ax=='R':
            for anchor in [key+'shock',key+'strike',key+'spring']:
                for lower in ('s2','s4'):
                    beam(anchor,'lower'+s+'0'+lower,2900000,85)
            beam(a,'Ra'+('53' if s=='LH' else '03'),3300000,105)
        levers.append((p,e))
    (l,a),(r,b)=levers
    for e in [a,b]:
        for d in [l,r]:beam(e,d,4100000,105)
    beam(l,r,4500000,115)
    # GJ/L with explicit lever and bushing compliance allowance.
    rate=79e9*math.pi*(c['bar_mm']/1000)**4/32/(norm(pos[l]-pos[r])/1000)*c['bar_efficiency']
    if rate>0:torsion(a,l,r,b,round(rate,2),18,ax+'stabilizer')
    groups[ax+'bar']+=[l,r]

    for ending in ['tower','cap','spring','strike']:
        beam(ax+'LH'+ending,ax+'RH'+ending,3800000,100)
    for anchor in [ax+'diff0',ax+'diff1',ax+'diff2',ax+'diff3']:
        beam(anchor,ax+'diff5',3600000,110)
# Steering box, rotating pitman, ball-jointed drag and tie links.
sector=P['04 Pitman','sector']
sa=attach('sectorLo',sector-Z*52,'body',4)
sb=attach('sectorHi',sector+Z*142,'body',4)
pit=node('pit',P['05 Drag link','pitman ball center'],'pitman',3.3,True)
beam(pit,sa,5600000,145)
beam(pit,sb,5600000,145)
groups['pitman']+=[sa,sb]
hyd.append(['f21',sa,sb,pit,dict(spring=20500,damp=8,deform='FLT_MAX',strength='FLT_MAX',
            factor=-.69,steeringWheelLock=630,inRate=2.7,outRate=2.7,inputSource='steering_input')])
# Steering damper acts near pitman ball, not on tie rod.
dam=attach('damper',P['06 Steering damper','fixed damper'],'body',3)
beam(pit,dam,0,970)
for ax in ['F','R']:
    for i,s in enumerate(SIDES):
        sg=1-2*i
        key=ax+s
        wms=P['front' if ax=='F' else 'rear',s+' WMS']
        w1=node(key+'out',wms+X*sg*130,key,5.8)
        w2=node(key+'in',wms-X*sg*130,key,5.8)
        if ax=='F':
            kn='08 '+s+' knuckle'
            lo,hi=[attach(key+k,P[kn,k+' bearing center'],ax,4.6,True) for k in ['lower','upper']]
            tie=node(key+'tie',P['02 Tie rod',s+' ball center'],key,3.3,True)
            knodes=[lo,hi,w1,w2,tie]
            if s=='RH':
                relay=node('relay',P['05 Drag link','RH relay ball center'],key,3.5,True)
                knodes.append(relay)
                beam(relay,pit,5400000,145)
            # Off-axis brake ear maintains knuckle shape independently of kingpin.
            brake=node(key+'brake',wms-X*sg*65+Y*96+Z*81,key,3,True)
            knodes.append(brake)
            cage(knodes,5500000,142)
            groups[key]+=[lo,hi]
            hull(knodes)
            arm=brake
        else:
            for n in [w1,w2]:support(n,bases['R'],5100000,155,7)
            beam(w1,w2,5600000,155)
            arm='Ra51' if s=='LH' else 'Ra01'
            groups['R']+=[w1,w2]
        # The two axes are centered at the WMS for the zero-offset test wheel.
        code=ax+s[0]
        wt=dict(brakeTorque=2900 if ax=='F' else 1770,parkingTorque=0 if ax=='F' else 2350,
            brakeSpring=75,enableBrakeThermals=False,hasTire=True,hubRadius=.2032,hubWidth=.178,
            radius=.40195,tireWidth=.265,numRays=24,pressurePSI=32,hubNodeWeight=.30,nodeWeight=.46,
            frictionCoef=1.04,slidingFrictionCoef=.83,hubFrictionCoef=.45,nodeMaterial='|NM_RUBBER',
            hubNodeMaterial='|NM_METAL',collision=True,selfCollision=False,hubCollision=True,
            wheelTreadBeamSpring=290000,wheelTreadBeamDamp=35,wheelSideBeamSpring=91000,wheelSideBeamDamp=22,
            wheelReinfBeamSpring=115000,wheelReinfBeamDamp=18,wheelPeripheryBeamSpring=340000,
            wheelPeripheryBeamDamp=33,hubBeamSpring=880000,hubBeamDamp=22,hubTreadBeamSpring=900000,
            hubTreadBeamDamp=20,hubPeripheryBeamSpring=1050000,hubPeripheryBeamDamp=20,
            hubSideBeamSpring=950000,hubSideBeamDamp=20,beamSpring=230000,beamDamp=25,
            beamDeform=90000,beamStrength=170000,hubBeamDeform=120000,hubBeamStrength=200000)
        if ax=='F':wt.update({'steerAxisUp:':hi,'steerAxisDown:':lo})
        wheels.append([code,'rim'+code,'tread'+code,w1,w2,9999,arm,-sg,wt])
beam('FLHtie','FRHtie',5300000,145)

# Resist twist of the welded axle tube between the two radius-arm saddles.
# Use opposing surface lines for leverage. All four points belong to the
# axle, so compliance at the bolt and free steering about the races remain.
for j,seat in enumerate(('upper','lower','lower','upper')):
    torsion('FRH'+seat,'Fa0'+str(j),'Fa5'+str(j),'FLH'+seat,32000,12,'housing'+str(j))
for s in SIDES:
    for q in ('lower','upper'):
        for k in ('0s4','1s4','0s5','1s5'):
            beam('F'+s+q,'rad'+s+k,4700000,120)
for j in range(4):
    # Carry saddle torque across the center, where the casting is deepest.
    k='0s4' if j>1 else '1s4'
    torsion('radRH'+k,'Fa1'+str(j),'Fa4'+str(j),'radLH'+k,18000,6,'saddle'+str(j))

# Ball-jointed tubes carry a triangular collision section, free to roll.
for g,left,right in [('tie','FRHtie','FLHtie'),('drag','relay','pit')]:
    c=(pos[left]+pos[right])/2
    u=unit(pos[right]-pos[left])
    v=unit(np.cross(u,Z))
    mid=[node(g+str(i),c+spin(u,i*120)@v*15,g,1.35,True) for i in range(3)]
    cage(mid,2100000,45)
    for j,a in enumerate(mid):
        for b in [left,right]:
            beam(a,b,2850000,75)
        tris.extend([[left,a,mid[j-1]],[right,mid[j-1],a]])
    # The tubes float in roll about the line between their ball joints.
# Extra binding sets only affect graphics. Never tie a shock across the axle structurally.
for ax in 'FR':
    for side in SIDES:
        k=ax+side
        def nearest(group,n,howmany):
            return sorted(groups[group],key=lambda b:norm(pos[b]-pos[n]))[:howmany]
        groups[k+'coil']+=nearest(ax,k+'spring',5)[1:]+nearest('body',k+'tower',5)[1:]
        groups[k+'top']=nearest('body',k+'cap',12)+nearest(ax,k+'shock',4)
        groups[k+'bottom']=nearest(ax,k+'shock',14)+nearest('body',k+'cap',4)
        groups[k+'drop']=[k+'tip',k+'stud',k+'d']+nearest('body',k+'stud',4)[1:]
        groups[k+'rubber']=nearest('body',k+'stop',4)+[k+'strike']
groups['tie']+=['FLHtie','FRHtie','FLHlower','FRHlower','FLHbrake','FRHbrake']
groups['drag']+=['relay','pit','FRHlower','sectorLo','sectorHi']
groups['steerdamp']=['damper','pit','sectorLo','sectorHi','f01']
def write_json(name,body):
    (OUT/name).write_text(json.dumps(body,indent=1,allow_nan=False)+'\n')
nodes=[['id','posX','posY','posZ']]
for n,p in pos.items():
    ng=[k for k,ns in groups.items() if n in ns]
    nodes.append([n,*np.round((p+offset)*.001,7),dict(nodeWeight=mass[n],group=ng,
        collision=n in collide,selfCollision=False,nodeMaterial='|NM_METAL',frictionCoef=.52)])
beams=[['id1:','id2:'],dict(beamStrength='FLT_MAX',beamDeform='FLT_MAX')]+[[a,b,v] for (a,b),v in edge.items()]
part=dict(information=dict(authors='HHFP',name='J80 four-link engineering chassis',value=1),slotType='main',
          refNodes=[['ref:','back:','left:','up:','leftCorner:','rightCorner:'],['origin','back','left','up','f00','f01']],
          controller=[['fileName'],['vehicleController',{}]],
          cameraExternal=dict(distance=6.8,distanceMin=2.4,fov=55,offset=dict(x=0,y=0,z=.14)),
          nodes=nodes,beams=beams,triangles=[['id1:','id2:','id3:'],dict(dragCoef=0)]+tris,
          torsionbars=[['id1:','id2:','id3:','id4:']]+tors,torsionHydros=[['id1:','id2:','id3:','id4:']]+hyd,
          pressureWheels=[['name','hubGroup','group','node1:','node2:','nodeS','nodeArm:','wheelDir']]+wheels)
if (ROOT/'build/visuals.json').exists():
    part['flexbodies']=[['mesh','[group]:','nonFlexMaterials']]+json.loads((ROOT/'build/visuals.json').read_text())
write_json(ID+'.jbeam',{ID:part})
write_json('info.json',dict(Name='J80 Chassis Mule',Brand='HHFP',Type='Truck',BodyStyle='Chassis',
           default_pc='engineering',Years={'min':1995,'max':1997},Country='Japan',Author='HHFP'))
write_json('engineering.pc',dict(format=2,model=ID,parts={},vars={}))
write_json('info_engineering.json',dict(Configuration='Suspension lab • unpowered',Description='Ballasted rolling chassis, 265/75R16, steering and brakes. Tow or use a ramp.',Value=1))
report=dict(structural_nodes=len(pos),structural_kg=round(sum(mass.values()),3),beams=len(edge),
            triangles=len(tris),torsion_bars=len(tors),bushed_eyes=len(tags['bushes']),wheel_count=len(wheels))
print(report)
assert all(len(set(t))==3 for t in tris)
assert all(sum(n in e for e in edge)>=3 for n in pos)
assert len(tags['bushes'])==18
(ROOT/'build/graph.json').write_text(json.dumps(dict(groups=groups,bushes=tags['bushes'],report=report),indent=1))
