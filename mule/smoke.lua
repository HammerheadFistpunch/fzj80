require("lua/console/console-lib").initConsole()
local be=initBeamEngine(2000)
local test=jsonReadFile('/case.json') or {height=.46,roll=0}
local dir='vehicles/hhfp_j80_mule/'
local bundle=assert(require("jbeam/loader").loadVehicleStage1(1,dir,nil))
-- Roll the expanded graph as a rigid unit for a one-sided landing.
local t=math.rad(test.roll or 0)
for _,n in pairs(bundle.vdata.nodes) do
  local x,z=n.pos.x,n.pos.z
  n.pos.x=x*math.cos(t)+z*math.sin(t)
  n.pos.z=z*math.cos(t)-x*math.sin(t)
end
local obj=assert(be:spawnObject2(1,dir,lpack.encode({vdata=bundle.vdata,config=bundle.config}),Vector3(0,0,test.height)))
print('SPAWN',obj:getNodeCount(),obj:getBeamCount())
obj:queueLuaCommand([[
obj:setSleepingEnabled(false)
local id={}
for _,n in pairs(v.data.nodes) do if n.name then id[n.name]=n.cid end end
local function p(n) return obj:getNodePosition(id[n]) end
function steer(t)
  input.event('steering',t/.69,FILTER_DIRECT)
  electrics.values.steering_input=t/.69
end
-- Test rig only. Lift through paired hub nodes, without constraining travel.
function jack(load)
  for _,corner in ipairs({'FLH','RRH'}) do
    for _,side in ipairs({'in','out'}) do
      obj:applyForceVector(id[corner..side],vec3(0,0,load*.5))
    end
  end
end
function sample(label)
  local function span(a,b) return (p(a)-p(b)):length()*1000 end
  local function angle(a,b)
    local d=p(b)-p(a)
    return math.deg(math.atan2(d.y,d.x))
  end
  local x={label,obj:getPosition().z,obj:getVelocity().z}
  for _,s in ipairs({'FLH','FRH','RLH','RRH'}) do
    table.insert(x,span(s..'shock',s..'cap'))
    table.insert(x,span(s..'spring',s..'tower'))
    table.insert(x,span(s..'stop',s..'strike'))
  end
  table.insert(x,angle('FLHin','FLHout'))
  table.insert(x,angle('FRHout','FRHin'))
  local yaxis=(p('back')-p('origin')):normalized()
  local xaxis=(p('left')-p('origin')):normalized()
  local zaxis=xaxis:cross(yaxis):normalized()
  local function deg(d,a,b) return math.deg(math.atan2(d:dot(a),d:dot(b))) end
  local function pitch(ax,sign,world)
    local d=p(ax..'diff5')-(p(ax..'diff2')+p(ax..'diff3'))*0.5
    local up=(p(ax..'diff1')-p(ax..'diff0'))/288
    local left=(p(ax..'diff3')-p(ax..'diff2'))/264
    -- Remove the measured carrier-to-pinion offset, in the axle basis.
    local nose=d-(left*34+up*50.1221)*sign
    if world then
      local horizon=vec3(yaxis.x,yaxis.y,0):normalized()
      return deg(nose,vec3(0,0,1),horizon*sign)
    end
    return deg(nose,zaxis,yaxis*sign)
  end
  local boltshift,misalignment,eyes=0,0,0
  for name,idx in pairs(id) do
    if string.match(name,'e0$') then
      local k=string.sub(name,1,-3)
      if id[k..'s0'] then
        eyes=eyes+1
        boltshift=math.max(boltshift,(p(name)+p(k..'e1')-p(k..'s0')-p(k..'s1')):length()*500)
        local bolt=(p(k..'s0')-p(k..'s1')):normalized()
        local sleeve=(p(name)-p(k..'e1')):normalized()
        misalignment=math.max(misalignment,math.deg(math.atan2(bolt:cross(sleeve):length(),bolt:dot(sleeve))))
      end
    end
  end
  assert(eyes==18)
  local function center(s)
    return (p(s..'out')+p(s..'in'))*.5
  end
  local fl,fr,rl,rr=center('FLH'),center('FRH'),center('RLH'),center('RRH')
  print(string.format("AXLES %d %.3f %.3f %.3f %.3f %.3f",label,
    ((rl+rr-fl-fr)*500):dot(yaxis),(fl-fr):length()*1000,(rl-rr):length()*1000,
    ((fl-fr)-(rl-rr)):dot(zaxis)*1000,misalignment))
  -- Separate axle flex from rigid axle roll and wheel steering.
  local function mid(k) return (p(k..'0')+p(k..'1'))*.5 end
  local function axleRoll(ax)
    local d=mid(ax..'a5')-mid(ax..'a0')
    return deg(d,zaxis,xaxis)
  end
  local function cast(s)
    local d=p("F"..s.."upper")-p("F"..s.."lower")
    local l=(mid('Fa5')-mid('Fa0')):normalized()
    local a=(p('Fa01')+p('Fa51')+p('Fa02')+p('Fa52')-p('Fa00')-p('Fa50')-p('Fa03')-p('Fa53')):normalized()
    -- Top edge midpoint is 2 mm forward of the lower one over 97 mm height.
    local b=(a:cross(l)*97+a*2):normalized()
    return deg(d,b,l:cross(b))
  end
  local function dist(k,l) return (mid(k)-mid(l)):length()*1000 end
  print(string.format('FLEX %d %.3f %.3f %.3f %.3f %.3f %.3f %.3f %.3f %.3f %.3f %.3f %.3f',label,
    axleRoll('F'),axleRoll('R'),cast('LH'),cast('RH'),
    dist('radLH1e','radLH2e'),dist('radRH1e','radRH2e'),dist('lowerLH0e','lowerLH1e'),dist('lowerRH0e','lowerRH1e'),
    dist('upperLH0e','upperLH1e'),dist('upperRH0e','upperRH1e'),dist('panF0e','panF1e'),dist('panR0e','panR1e')))
  local function torsionAngle(ax)
    local function lever(side)
      local d=p(ax..side..'tip')-p(ax..side..'d')
      local line=(p(ax..'LHd')-p(ax..'RHd')):normalized()
      local sideaxis=zaxis:cross(line):normalized()
      return math.atan2(d:dot(line:cross(sideaxis)),d:dot(sideaxis))
    end
    return math.deg(math.atan2(math.sin(lever("LH")-lever("RH")),math.cos(lever("LH")-lever("RH"))))
  end
  local function lean(s)
    local d=p("F"..s.."upper")-p("F"..s.."lower")
    return math.deg(math.atan2(d.y,d.z))
  end
  print(string.format("TWIST %d %.3f %.3f %.3f %.3f",label,torsionAngle('F'),torsionAngle('R'),lean('LH'),lean('RH')))
  print(string.format("WORLD %d %.3f %.3f %.3f %.3f",label,lean('LH'),lean('RH'),pitch('F',1,true),pitch('R',-1,true)))
  print(string.format("MEASURE %d %.3f %.3f %.3f %.3f %.3f %.3f %.3f", label,
    deg(p('FLHupper')-p('FLHlower'),yaxis,zaxis),deg(p('FRHupper')-p('FRHlower'),yaxis,zaxis),
    pitch('F',1),pitch('R',-1),boltshift,deg(p('FLHout')-p('FLHin'),yaxis,xaxis),deg(p('FRHin')-p('FRHout'),yaxis,xaxis)))
  print("SAMPLE "..table.concat(x," "))
end
sample(0)
]])
for j=1,2000 do
  local i=j/10
  if i>=80 and j%10==0 then obj:queueLuaCommand('steer('..(.67*math.sin((i-80)*math.pi/60))..')') end
  if test.jack and j>=500 and j<=1500 then
    local gain=math.min(1,(j-500)/400,(1500-j)/400)
    local cmd='jack('..(test.jack*gain)..')'
    for step=1,10 do
      obj:queueLuaCommand(cmd)
      be:update(.00050001,.00050001)
    end
  else
    be:update(.0050001,.0050001)
  end
  if be:instabilityDetected() then print('UNSTABLE',i) break end
  if j%10==0 or j<=200 then obj:queueLuaCommand("sample("..j..")") end
end
be:update(.005,.005)
print('ENDTEST',be:instabilityDetected())
