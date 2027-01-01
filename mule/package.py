"""Validate the local payload, package only mod files. Original alloys stay local."""
from pathlib import Path
import json,zipfile,xml.etree.ElementTree as ET,sys
root=Path(__file__).resolve().parents[1]
base=root/'build/sandbox/current'
v=base/'vehicles/hhfp_j80_mule'
private=(root/'build/wheel_source.txt').read_text().strip()=='private'
out=root/('dist/HHFP_J80_Mule_local.zip' if private else 'mule/HHFP_J80_Mule.zip')
out.parent.mkdir(exist_ok=True)
j=json.loads((v/'hhfp_j80_mule.jbeam').read_text())['hhfp_j80_mule']
mats=json.loads((v/'main.materials.json').read_text())
dae=ET.parse(v/'hhfp80.dae')
meshes={o.get('name') for o in dae.findall('.//{*}node')}
materials={o.get('name') for o in dae.findall('.//{*}material')}
assert materials<=set(mats),materials-set(mats)
assert len(meshes)==47 and meshes=={r[0] for r in j['flexbodies'][1:]}
nodes={r[0] for r in j['nodes'][1:]}
assert len(nodes)==len(j['nodes'])-1
groups={g for r in j['nodes'][1:] for g in r[-1]['group']}
for w in j['pressureWheels'][1:]:
    groups.update(w[1:3])
    assert {w[3],w[4],w[6]}<=nodes
for n,g,opts in j['flexbodies'][1:]:assert set(g)<=groups
for section,count in [('beams',2),('triangles',3),('torsionbars',4),('torsionHydros',4)]:
    for row in j[section][1:]:
        if isinstance(row,list):assert set(row[:count])<=nodes
files=['hhfp_j80_mule.jbeam','hhfp80.dae','main.materials.json','info.json','info_engineering.json','engineering.pc']
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
    for name in files:z.write(v/name,(v/name).relative_to(base).as_posix())
    if private and (root/'build/engineering.png').exists():
        for name in ['default.png','engineering.png']:
            z.write(root/'build/engineering.png','vehicles/hhfp_j80_mule/'+name)
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(out,out.stat().st_size,"bytes")
