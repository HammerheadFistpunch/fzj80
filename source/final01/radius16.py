"""Form the E brackets around the rail, preserving the original pivot and doublers."""
def radius_mounts():
 global base,group,ax
 base=V((0,-855,0))
 for sign,key,side in [(1,'e','LH'),(-1,'E','RH')]:
  ax=side+' radius support'
  group=bpy.data.objects[key+' E inner pressed cheek'].users_collection[0]
  def replace(name,new):
   old=bpy.data.objects[key+' '+name]
   old.data=new.data
   objects.remove(new)
   bpy.data.objects.remove(new,do_unlink=True)
  for inner,x in [(True,362),(False,435)]:
   # Cross sections: center x,z, normal angle, leading and trailing edges.
   rows=[(x,z,0,a,b) for z,a,b in [(70.47,-24,15),(72,-33,22),(76,-40,30),
          (84,-46,42),(102,-61,55),(115,-80,64),(123,-88,72)]]
   if inner:
    # Two radiused folds below the bottom seam. Leave a small weld root gap.
    for i in range(1,10):
     t=i*pi/18
     rows.append((354+8*cos(t),123+8*sin(t),10*i,-88-i,72+i))
    rows.append((334,131,90,-100,85))
    for i in range(1,10):
     t=i*pi/18
     rows.append((334-11.6*sin(t),142.6-11.6*cos(t),90-10*i,-100-i,85+i))
    rows.extend([(322.4,z,0,a,b) for z,a,b in [(157,-112,106),(172,-106,112),(207,-89,95),(233,-70,80),(244,-60,68),(249,-49,56),(251,-36,43)]])
    contact=324.75
   else:
    rows.extend([(435,135,0,-96,83),(433,146,19,-107,94),(426,160,33,-111,104),
                 (403,191,37,-101,103),(396,202,24,-94,98),(393,211,9,-87,93),
                 (392.6,219,0,-79,87),(392.6,232,0,-70,78),(392.6,242,0,-56,62),(392.6,246,0,-37,45)])
    contact=390.25
   rings=[[(sign*(u+h*cos(radians(a))),y,z+h*sin(radians(a)))
           for h,y in [(-2.25,f),(2.25,f),(2.25,r),(-2.25,r)]] for u,z,a,f,r in rows]
   cheek=wrap('cheek',rings,plateM,True)
   cut(cheek,[((sign*x,0,105),X,18.5,16)])
   soften(cheek,.75)
   replace('E '+('inner' if inner else 'outer')+' pressed cheek',cheek)
   z,w=(250,38) if inner else (245,37)
   cyl('top weld',(sign*contact,2,z),Y,1.65,2*w,edge,16)
  # Close the rear of the clevis below the frame floor.
  gusset=wrap('gusset',[[(sign*u,y+d,z) for u,d in [(362,-2),(435,-2),(435,2),(362,2)]]
                         for y,z in [(45,92),(58,110),(68,123),(70,126)]],plateM)
  replace('closed end gusset',soften(gusset,.65))
 bpy.context.view_layer.update()
radius_mounts()

