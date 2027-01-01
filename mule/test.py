"""Exercise the actual 0.41 vehicle loader and physics console. No installed mods."""
from pathlib import Path
import json,math,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
G=Path(sys.argv[1]) if len(sys.argv)>1 else Path(r'C:\Program Files (x86)\Steam\steamapps\common\BeamNG.drive')
ID='hhfp_j80_mule'
src=ROOT/'build/sandbox/current/vehicles'/ID
U=ROOT/'build/physics'
folder=U/'current'
vehicle=folder/'vehicles'/ID
vehicle.mkdir(parents=True,exist_ok=True)
for filename in ('info.json','engineering.pc','info_engineering.json'):
    shutil.copyfile(src/filename,vehicle/filename)
shutil.copyfile(ROOT/'mule/smoke.lua',folder/'smoke.lua')
def stage(variant):
    # Each comparison starts from the released JBeam, in a separate user path.
    data=json.loads((src/(ID+'.jbeam')).read_text())
    part=data[ID]
    changed=0
    if variant=='unbraced':
        part['torsionbars']=[r for r in part['torsionbars'] if isinstance(r[-1],str) or
                             not r[-1]['name'].startswith(('housing','saddle'))]
        braces={tuple(sorted(('F'+s+q,'rad'+s+k))) for s in ('LH','RH') for q in ('lower','upper')
                for k in ('0s4','1s4','0s5','1s5')}
        part['beams']=part['beams'][:2]+[r for r in part['beams'][2:] if tuple(sorted(r[:2])) not in braces]
        assert len(part['torsionbars'])==21
    if variant=='no_bars':
        rows=part['torsionbars']
        part['torsionbars']=[rows[0]]+[r for r in rows[1:] if not r[-1]['name'].endswith('stabilizer')]
        assert len(part['torsionbars'])==len(rows)-2
    for a,b,opt in part['beams'][2:]:
        if variant=='no_damping' and opt.get('name','').startswith('shock_'):
            for key in ['beamDamp','beamDampRebound','beamDampFast','beamDampReboundFast']:
                opt[key]=0
        elif variant=='no_stops' and (a.endswith('stop') or b.endswith('stop')):
            if opt['beamType']!='|BOUNDED':continue
            for key in ['beamLimitSpring','beamLimitDamp','beamLimitDampRebound']:
                opt[key]=0
        elif variant=='stiffer_coils' and opt['beamType']=='|ANISOTROPIC':
            opt['beamSpring']*=1.1
        elif variant=='firmer_rubber' and a[:-2]==b[:-2] and {a[-2],b[-2]}=={'s','e'} and opt['beamType']=='|BOUNDED':
            opt['beamSpring']*=1.5
        else:
            continue
        changed+=1
    assert changed=={'no_damping':4,'no_stops':4,'stiffer_coils':4,'firmer_rubber':180}.get(variant,0), (variant,changed)
    (vehicle/(ID+'.jbeam')).write_text(json.dumps(data))
reports={}
shock=json.loads((ROOT/'data/shock_lengths_mm.json').read_text())
cfg=json.loads((ROOT/'mule/calibration.json').read_text())
cases=[('settle',.46,0),('drop',.65,0),('left',.61,-4),('right',.61,4),('diagonal',.46,0),
       ('unbraced',.46,0),('no_bars',.46,0),('no_damping',.65,0),('no_stops',.65,0),('stiffer_coils',.46,0),('firmer_rubber',.65,0)]
for name,height,roll in cases:
    stage(name)
    jack=6300 if name in ('diagonal','no_bars','unbraced') else None
    (folder/'case.json').write_text(json.dumps(dict(height=height,roll=roll,**({'jack':jack} if jack else {}))))
    result=subprocess.run([str(G/'Bin64/console.x64.exe'),'-userpath',str(U),'file','/smoke.lua'],
             cwd=G,capture_output=True,timeout=90,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    log=(result.stdout+result.stderr).decode(errors='replace')
    (ROOT/f'build/{name}.log').write_text(log,encoding='utf-8')
    assert not result.returncode and 'ENDTEST\tfalse' in log and 'UNSTABLE' not in log and 'FATAL' not in log and '|E|' not in log,name
    def rows(tag):
        return {int(x[1])/10:[float(v) for v in x[2:]] for x in map(str.split,log.splitlines()) if x and x[0]==tag}
    poses=rows("MEASURE")
    motion=rows("SAMPLE")
    bars=rows("TWIST")
    world=rows("WORLD")
    axles=rows("AXLES")
    flex=rows('FLEX')
    assert set(flex)==set(axles)==set(world)==set(poses)==set(motion)==set(bars)
    assert all(abs(a-b)<.05 for a,b in zip(axles[0][:3],[2850,1612.9,1612.9]))
    assert all(abs(a-4)<.05 for a in poses[0][:4])
    count=next(list(map(int,s.split()[1:])) for s in log.splitlines() if s.startswith("SPAWN"))
    assert len(motion)==381 and len(poses)==len(motion)
    assert all(math.isfinite(v) for r in [poses,motion,bars,world,axles,flex] for a in r.values() for v in a)
    stats=dict(nodes=count[0],beams=count[1],seconds=10,roll_deg=roll,reference_height_m=height,
               start_angles=poses[0][:4],ground_angles_4s=world[80],ground_angles_10s=world[200],frame_relative_angles_4s=poses[80][:4],frame_relative_angles_10s=poses[200][:4],
               right_road_wheel_deg=poses[110][-2:],left_road_wheel_deg=poses[170][-2:],
               max_eye_shift_mm=max(p[4] for p in poses.values()),
               max_sleeve_tilt_deg=max(a[4] for a in axles.values()),
               max_cross_axle_mm=max(abs(a[3]) for a in axles.values()),
               wheelbase_mm_4s=axles[80][0],wms_mm_4s=axles[80][1:3],
               max_twist_deg=[max(abs(b[i]) for b in bars.values()) for i in range(2)])
    stats['max_kingpin_split_deg']=round(max(abs(a[2]-a[3]) for a in flex.values()),3)
    stats['max_link_span_change_mm']=round(max(abs(a[i]-flex[0][i]) for a in flex.values() for i in range(4,12)),3)
    stats['peak_axle_roll_deg']=[max(abs(a[i]) for a in flex.values()) for i in (0,1)]
    if jack:stats['jack_N_per_corner']=jack
    stats['shock_rms_mm']=round(math.sqrt(sum((motion[t][i]-motion[80][i])**2 for t in range(20,60)
                                               for i in (2,5,8,11))/160),3)
    print(name,stats['max_cross_axle_mm'],stats['shock_rms_mm'],stats['right_road_wheel_deg'],flush=True)
    assert max(stats['right_road_wheel_deg']) < -10 and min(stats['left_road_wheel_deg'])>10
    assert stats['max_eye_shift_mm']<15
    for i,k in enumerate(['FL','FR','RL','RR']):
        j=2+i*3
        axle='Front' if i<2 else 'Rear'
        spec=shock[axle+' '+k[1]+'H shock']
        lo,hi=spec['compressed_mm'],spec['extended_mm']
        hardware=spec['mount_span_mm']-spec['installed_mm']
        gap=cfg[axle]['gap_mm']
        assert abs(motion[0][j]-spec['mount_span_mm'])<.05
        lengths=[a[j]-hardware for a in motion.values()]
        compression=max(motion[0][j+2]-gap-a[j+2] for a in motion.values())
        stats[k]=dict(min_mm=round(min(lengths),2),max_mm=round(max(lengths),2),
            compression_margin_mm=round(min(lengths)-lo,2),extension_margin_mm=round(hi-max(lengths),2),
            stop_compression_mm=round(max(0,compression),2),
            settled_spring_mm=round(motion[80][j+1],2),settled_shock_mm=round(motion[80][j]-hardware,2))
        if name not in ('settle','drop','left','right','diagonal'):continue
        assert stats[k]['compression_margin_mm']>=0 and stats[k]['extension_margin_mm']>=0
    reports[name]=stats
    print(name,stats['frame_relative_angles_10s'],stats['max_eye_shift_mm'],stats['max_twist_deg'],
          [(stats[k]['compression_margin_mm'],stats[k]['extension_margin_mm'],stats[k]['stop_compression_mm']) for k in ('FL','FR','RL','RR')])
# The following are regression tests on this rig, not Toyota specifications.
d=reports['drop']
art=reports['diagonal']
assert art['max_cross_axle_mm']>100
assert art['max_cross_axle_mm']<reports['no_bars']['max_cross_axle_mm']
assert art['max_kingpin_split_deg']<min(1.5,reports['unbraced']['max_kingpin_split_deg']*.25)
assert art['max_link_span_change_mm']<1
assert d['shock_rms_mm']<reports['no_damping']['shock_rms_mm']*.5
assert reports['firmer_rubber']['max_eye_shift_mm']<d['max_eye_shift_mm']
for k in ('FL','FR','RL','RR'):
    assert reports['stiffer_coils'][k]['settled_spring_mm']>reports['settle'][k]['settled_spring_mm']
    assert 0<d[k]['stop_compression_mm']<reports['no_stops'][k]['stop_compression_mm']
stage('settle')
(ROOT/'validation/mule_results.json').write_text(json.dumps(reports,indent=2)+'\n')
