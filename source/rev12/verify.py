from pathlib import Path
def read(n):
 d={}
 for line in next(Path('../rev%d/deliverable'%n).glob('*Assembled*.obj')).read_text().splitlines():
  if line.startswith('o '):d[line]=a=[]
  if line.startswith('v '):a.append(line)
 return d
a,b=read(11),read(12)
print(len(a),len(b),[k for k in set(a)|set(b) if a.get(k)!=b.get(k)][:20])
