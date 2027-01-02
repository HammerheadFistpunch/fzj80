"""Complete 08. Run after steering.py in final.py. Axle-local millimetres.
The J80 images drive the relative shapes. All unmeasured profiles are provisional.
"""
def build_third_member(front):
    global group,ax,base
    base=V()
    ax='F' if front else 'R'
    sign=1 if front else -1
    carrier=design[ax,'Carrier center']
    d=V((0,sign*cos(radians(4)),sin(radians(4))))
    up=V((0,-sign*sin(radians(4)),cos(radians(4))))
    def pos(x,t,z):
        return carrier+X*x+d*t+up*z
    # Preserve the original hypoid and lateral offsets. Only front projection changes.
    dx,h=sign*34,sign*50
    face=design[ax,'Companion flange face']
    tface=round((face-carrier).dot(d),3)
    assert (pos(dx,tface,h)-face).length<.01
    def shift(ob,dt):
        ob.matrix_world=Matrix.Translation(d*(dt*.001))@ob.matrix_world
    def part(name):
        return bpy.data.objects[ax+' '+name]
    group=part('Cast pinion snout').users_collection[0]
    bodymat=mat(ax+' | Cast carrier',(.225,.249,.257))
    for n in ('Cast pinion snout','seal lip','Pinion seal','Companion neck','flange fillet'):
        remove(part(n))
    if front:
        for n in ('Propeller flange','Pinion nut','Pinion nut washer'):
            shift(part(n),tface-232)
        # Seat the actuator on the short flat beside the high pinion.
        for ob in bpy.data.collections['Front | E-locker actuator'].objects:
            if ob.type=='MESH':shift(ob,-14)
        # Machine the flat beneath the motor. The existing motor base seats here.
        bpy.context.view_layer.update()
        for n in ('reduction case','gasket'):
            cut(part(n),[(pos(-101,111,61),up,55,44)])
    def sections(name,stations,power=.89):
        rings=[]
        for t,x,z,rx,low,high in stations:
            def profile(v):
                return math.copysign(abs(v)**power,v)
            rings.append([pos(x+rx*profile(cos(a)),t,z+(high if sin(a)>0 else low)*profile(sin(a)))
                          for a in (j*pi/48 for j in range(96))])
        return wrap(name,rings,bodymat,True)
    def web(name,stations):
        # Rounded cast ribs. Each row describes opposite ends of the rib section.
        rings=[]
        for t,x1,z1,x2,z2,w in stations:
            v=V((x2-x1,z2-z1)).normalized()
            rings.append([pos(x1+v.x*x-v.y*y,t,z1+v.y*x+v.x*y)
                          for a,x0 in [(pi/2,0),(-pi/2,math.hypot(x2-x1,z2-z1))]
                          for th in (a+j*pi/6 for j in range(7))
                          for x,y in [(x0+w*cos(th),w*sin(th))]])
        return wrap(name,rings,bodymat,True)
    if front:
        sections('Carrier bell',[(60,0,0,98,97,98),(69,0,0,97,95,96),
            (86,1,2,92,92,91),(101,3,6,85,87,84),(110,7,10,78,78,80),
            (121,10,14,67,62,73),(132,17,21,54,44,66),
            (139,23,31,46,32,56),(145,29,44,38,27,43),(150,33,49,30,24,35)])
        # High pinion. The lower side of the bearing tunnel runs above the tie rod.
        sections('Cast pinion snout',[(87,19,43,61,68,52),(116,27,46,52,49,48),
            (141,33,50,45,34,44),(153,34,50,42,33,42),(173,34,50,40,33,41),
            (197,34,50,40,34,40),(209,34,50,40,35,40),(218,34,50,41,37,41),
            (230,34,50,42,41,42),(235,34,50,42,42,42),(242,34,50,42,42,42)],.98)
        for s in (-1,1):
            for j in (-1,1):
                # Longitudinal webs converge to the nose, leaving the underside open.
                web('Carrier side rib',[(61,s*51,25+j*25,s*96,21+j*27,6.5),
                      (95,9+s*39,31+j*23,7+s*91,28+j*25,6.3),
                      (131,26+s*27,40+j*21,22+s*69,34+j*23,5.3),
                      (176,34+s*24,48+j*19,33+s*49,46+j*20,4.6),
                      (210,34+s*25,50+j*18,34+s*37,50+j*18,3.8),
                      (229,34+s*24,50+j*18,34+s*34,50+j*18,3)])
        web('Carrier keel',[(61,30,-46,29,-99,5.5),(95,31,-41,31,-90,5.5),
            (118,32,-15,32,-65,5),(139,33,25,33,-22,4.5),(157,34,28,34,16,3.5)])
        web('Carrier diagonal brace',[(61,-29,-55,-62,-81,5),(96,-11,-34,-49,-76,5),
            (119,12,0,-21,-56,4.6),(137,28,21,10,-20,3.6),(147,33,30,31,18,3)])
        sections('Locker pedestal',[(61,-80,4,38,42,44),(72,-84,4,39,43,44),
                  (84,-87,4,39,42,43),(89,-88,4,39,40,40)])
    else:
        sections('Carrier bell',[(60,0,0,114,114,114),(76,0,-1,111,111,111),
            (98,-1,-3,105,105,105),(113,-4,-7,97,97,97),(134,-8,-13,79,79,80),
            (149,-16,-23,61,67,62),(160,-23,-33,47,55,44),(169,-31,-43,35,41,32)])
        sections('Cast pinion snout',[(88,-19,-41,65,64,65),(132,-28,-47,55,53,50),
            (151,-32,-50,48,47,46),(176,-34,-50,45,45,44),(217,-34,-50,43,43,43),
            (227,-34,-50,42,42,42)],.96)
        for s in (-1,1):
            for j in (-1,1):
                web('Carrier side rib',[(61,s*68,-29+j*30,s*111,-30+j*27,6),
                    (97,s*60,-35+j*23,s*102,-35+j*29,5.8),
                    (131,-11+s*35,-37+j*18,-10+s*85,-34+j*27,5.4),
                    (163,-30+s*29,-43+j*18,-26+s*60,-39+j*24,4.8),
                    (204,-34+s*26,-48+j*18,-34+s*43,-47+j*21,4.2),
                    (219,-34+s*27,-50+j*17,-34+s*36,-50+j*19,3.4)])
        web('Carrier dorsal web',[(61,0,79,0,115,6),(100,-3,44,-2,103,5.5),
             (134,-14,8,-9,73,5),(166,-27,-23,-19,31,4.7),
             (188,-34,-20,-29,1,4),(204,-34,-15,-34,-8,3.6)])
        # Folded guard around the rear actuator motor with open connector side.
        guard=mat('Locker | pressed shield',(.216,.235,.246))
        outline=[(-61,-18),(-59,74),(-49,82),(32,82),(37,72),(37,40),(13,40),
                 (13,-8),(46,-8),(46,-41),(39,-47),(-17,-47),(-45,-31)]
        plate('Locker shield',pos(-146,182,27),X,up,outline,3,guard,b=1)
        plate('Locker shield return',pos(-206,151,50),d,up,rect(62,80,6),3,guard,b=1)
        plate('Locker shield upper lip',pos(-154,160,109),X,d,rect(78,43,5),3,guard,b=1)
        turn('Shield emboss',pos(-164,183,47),d,[(-1,15),(0,16),(2,13),(3,9)],guard,48)
        for x,z in [(-158,-6),(-117,-9)]:
            rod('Guard standoff',pos(x,160,z),pos(x,181,z),5,guard)
            hexhead('Guard bolt',pos(x,183,z),d,6)
    # Machine local seats for the case hardware, independent of flange clocking.
    # The existing stud circles, nuts and washers stay in place.
    bpy.context.view_layer.update()
    recesses=[]
    for i in range(10):
        o=part('Carrier fastener %02d'%i)
        c=sum((o.matrix_world@v.co*1000 for v in o.data.vertices),V())/len(o.data.vertices)
        recesses.append((c+d*5,d,23,24))
    for o in list(group.objects):
        if not o.name.startswith((ax+' Carrier ',ax+' Locker pedestal')):continue
        vs=[v.co*1000 for v in o.data.vertices]
        holes=[(c,n,w,L) for c,n,w,L in recesses
               if any(abs((v-c).dot(n))<L*.5+4 and (v-c).cross(n).length<w*.5+12 for v in vs)]
        if front:
            holes.append((pos(-88,128,4),d,82,85))
            holes.append((pos(-101,111,83),up,57,100))
            holes.append((pos(-64,104,75),up,25,84))
        cut(o,holes)
    # Seat the elastomer inside a counterbore in the cast nose.
    cut(part('Cast pinion snout'),[(pos(dx,tface-27,h),d,74.6,18)])
    # Retain the four-hole companion flange. Fit the seal within the cast collar.
    end=pos(dx,tface-30,h)
    turn('seal lip',end,d,[(-6,37),(-6,42),(-4,44),(2,44),(4,42),(4,37)],bodymat,80,True)
    ring('Pinion seal',end,d,19,37,11,dark,80)
    turn('Companion neck',end,d,[(-7,19),(6,19),(7.5,24),(12,25),(16,29),(19,39)],steel,80)
    turn('flange fillet',end,d,[(4,20),(4,45),(6,45),(7,38),(7,22)],steel,80,True)
    bpy.context.view_layer.update()
    # Form opposed triangular stiffeners on the existing curved J80 housing.
    # Follow the actual pressed shell in each quadrant, keeping the tube ends
    # and the housing/register junction at their original stations.
    group=part('Banjo bowl').users_collection[0]
    for o in list(group.objects):
        if o.name.startswith(ax+' Pressed shoulder web'):remove(o)
    ob=next(o for o in group.objects if 'Pressed shell' in o.name)
    r0=122 if front else 141
    # The old stamped envelope continued through the gasket and into the casting.
    # Recess it only within the mating register and bury the seam under the flanges.
    def recess(p):
        rel=p*1000-carrier
        t=rel.dot(d)
        reach=math.hypot(rel.x,rel.dot(up))
        fade=max(0,min(1,(r0+1-reach)/12))
        return p-d*(max(0,t-46)*fade*.001)
    for item in list(group.objects):
        if item==ob or 'Longitudinal seam' in item.name:
            M=item.matrix_world.copy()
            inv=M.inverted()
            for v in item.data.vertices:
                if (M@v.co*1000-carrier).dot(d)>46:
                    v.co=inv@recess(M@v.co)
            item.data.update()
    skin=BVHTree.FromPolygons([ob.matrix_world@v.co*1000 for v in ob.data.vertices],
                              [p.vertices[:] for p in ob.data.polygons])
    platefinish=ob.data.materials[0]
    def weld(path):
        rings=[]
        for i,p in enumerate(path):
            axis=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            v=axis.cross(d).normalized()
            rings.append([p+v*cos(j*pi/6)*2.6+axis.cross(v)*sin(j*pi/6)*2.25
                          for j in range(12)])
        wrap('Shoulder fillet weld',rings,edge,True)
    for side in (-1,1):
        for face_sign in (-1,1):
            def stamped(t,f):
                z=f*(5+46*(1-t)**1.35)
                rx=sqrt((r0+2)**2-z*z)
                x=side*(rx*(1-t)+(r0+120)*t)
                p=skin.ray_cast(pos(x,face_sign*260,z),-face_sign*d)[0]
                assert p is not None
                return p
            def surface(t,f):
                crown=3.6+3*(1-f*f)*sin(pi*t)
                return stamped(t,f)+face_sign*d*crown
            rings=[]
            for i in range(33):
                t=i/32
                rings.append([surface(t,j/10) for j in range(-10,11)]+
                             [stamped(t,j/10)-face_sign*d*1.5 for j in range(10,-11,-1)])
            wrap('Pressed shoulder web',rings,platefinish,True)
            for f in (-1,1):
                weld([stamped(i/40,f)+face_sign*d*1.7 for i in range(41)])
            for t in (0,1):
                weld([stamped(t,j/10)+face_sign*d*1.65 for j in range(-10,11)])

for front08 in (True,False):
    build_third_member(front08)
