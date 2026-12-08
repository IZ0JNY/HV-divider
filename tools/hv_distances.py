import re,math,sys
s=open(sys.argv[1]).read()
nets=dict((m.group(1),m.group(2)) for m in re.finditer(r'\(net (\d+) "([^"]*)"\)',s))
pts=[]  # (x,y,r,net,tag)
for m in re.finditer(r'\(segment \(start ([\d.-]+) ([\d.-]+)\) \(end ([\d.-]+) ([\d.-]+)\) \(width ([\d.]+)\) \(layer "[^"]+"\) \(net (\d+)\)',s):
    x0,y0,x1,y1,w=map(float,m.groups()[:5]);n=nets[m.group(6)]
    L=math.hypot(x1-x0,y1-y0);k=max(1,int(L/0.5))
    for i in range(k+1): pts.append((x0+(x1-x0)*i/k,y0+(y1-y0)*i/k,w/2,n,'seg'))
for m in re.finditer(r'\(via \(at ([\d.-]+) ([\d.-]+)\) \(size ([\d.]+)\).*?\(net (\d+)\)',s):
    pts.append((float(m.group(1)),float(m.group(2)),float(m.group(3))/2,nets[m.group(4)],'via'))
# zones filled polygons
for z in re.finditer(r'\(zone \(net (\d+)\).*?(?=\n  \(zone |\n  \(gr_|\n  \(segment|\Z)',s,re.S):
    n=nets[z.group(1)]
    for fp in re.finditer(r'\(filled_polygon(.*?)\n    \)',z.group(0),re.S):
        for p in re.finditer(r'\(xy ([\d.-]+) ([\d.-]+)\)',fp.group(1)): pts.append((float(p.group(1)),float(p.group(2)),0,n,'zone'))
# footprint pads
for f in re.finditer(r'\(footprint "([^"]+)".*?\(at ([\d.-]+) ([\d.-]+)( [\d.-]+)?\)(.*?)\n  \)',s,re.S):
    fx,fy=float(f.group(2)),float(f.group(3));ang=math.radians(float(f.group(4) or 0))
    ref=re.search(r'"Reference" "([^"]+)"|fp_text reference "([^"]+)"',f.group(5));ref=[g for g in ref.groups() if g][0] if ref else '?'
    for p in re.finditer(r'\(pad "([^"]*)" (\w+) (\w+) \(at ([\d.-]+) ([\d.-]+)[^)]*\) \(size ([\d.]+) ([\d.]+)\)(?:.*?\(net (\d+))?',f.group(5)):
        px,py=float(p.group(4)),float(p.group(5));
        X=fx+px*math.cos(ang)+py*math.sin(ang);Y=fy-px*math.sin(ang)+py*math.cos(ang)
        sz=min(float(p.group(6)),float(p.group(7)))
        n=nets.get(p.group(8),'') if p.group(8) else ''
        if p.group(2)=='np_thru_hole' and float(p.group(6))>50: continue
        pts.append((X,Y,sz/2,n or ('NPTH' if p.group(2)=='np_thru_hole' else ''),ref+'.'+p.group(1)))
hv=[p for p in pts if p[3]=='Net-(J1-Pin_1)']
print(len(pts),len(hv), set(p[4] for p in hv if p[4] not in('seg','via','zone')))
best={}
for o in pts:
    if o[3]=='Net-(J1-Pin_1)': continue
    d=min(math.hypot(o[0]-h[0],o[1]-h[1])-o[2]-h[2] for h in hv)
    key=(o[3],o[4] if o[4] not in ('seg','via','zone') else o[4])
    if key not in best or d<best[key][0]: best[key]=(d,o[0],o[1])
for k,v in sorted(best.items(),key=lambda kv:kv[1][0])[:25]: print('%.1f'%v[0],k,'%.1f,%.1f'%(v[1],v[2]))
