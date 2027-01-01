"""Read-only Blender inspection. Run on the tracked chassis model."""
import bpy,csv,json,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out=root/"validation";out.mkdir(exist_ok=True)
scene=bpy.context.scene
objects=[o for o in scene.objects if o.type=="MESH"]
def pts(o):return [o.matrix_world@v.co for v in o.data.vertices]
def center(name):
 p=pts(bpy.data.objects[name]);return sum(p,Vector())/len(p)
def mm(p):return [round(float(x)*1000,5) for x in p]
with (out/"mesh_inventory.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f)
 w.writerow(["object","collections","parent","hidden_render","vertices","faces","centroid_x_mm","centroid_y_mm","centroid_z_mm","min_x_mm","min_y_mm","min_z_mm","max_x_mm","max_y_mm","max_z_mm","shape_keys","materials"])
 for o in sorted(objects,key=lambda a:a.name):
  p=pts(o)
  if not p:continue
  lo=Vector([min(v[i] for v in p) for i in range(3)])
  hi=Vector([max(v[i] for v in p) for i in range(3)])
  c=sum(p,Vector())/len(p)
  keys=o.data.shape_keys
  w.writerow([o.name,"; ".join(c.name for c in o.users_collection),o.parent.name if o.parent else "",o.hide_render,len(p),len(o.data.polygons),*mm(c),*mm(lo),*mm(hi),"; ".join(k.name for k in keys.key_blocks) if keys else "","; ".join(m.name for m in o.data.materials if m)])
res={"blender":bpy.app.version_string,"file":Path(bpy.data.filepath).name,"mesh_objects":len(objects),"visible_render_mesh_objects":sum(not o.hide_render for o in objects),"axes":{"x":"left","y":"rear","z":"up","units":"metres"},"knuckles":{},"pinion_nose_up_deg":{},"wms":{},"external_images":[{"name":i.name,"path":i.filepath,"packed":bool(i.packed_file)} for i in bpy.data.images if i.source=="FILE"],"note":"Mesh-derived inspection, not an independent physical measurement. WMS measured as max/min X of named WMS solids."}
for side,s in [("LH",1),("RH",-1)]:
 a=center("08 "+side+" knuckle lower outer race");b=center("08 "+side+" knuckle upper outer race");d=b-a
 res["knuckles"][side]={"lower_center_mm":mm(a),"upper_center_mm":mm(b),"caster_deg":math.degrees(math.atan2(d.y,d.z)),"sai_deg":math.degrees(math.atan2(-s*d.x,d.z))}
for prefix,sign in [("F",1),("R",-1)]:
 d=center(prefix+" Pinion nut")-center(prefix+" Pinion seal")
 res["pinion_nose_up_deg"][prefix]=math.degrees(math.atan2(d.z,sign*d.y))
 wheels=[o for o in objects if o.name.startswith(prefix+" ") and "WMS" in o.name]
 if wheels:
  xs=[v.x for o in wheels for v in pts(o)]
  res["wms"][prefix]={"objects":[o.name for o in wheels],"span_mm":(max(xs)-min(xs))*1000}
(out/"current_mesh_measurements.json").write_text(json.dumps(res,indent=2)+"\n",encoding="utf-8")
print(json.dumps(res,indent=2))
