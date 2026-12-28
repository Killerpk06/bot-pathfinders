import pcbnew,subprocess,json
from pcbnew import VECTOR2I,FromMM
F='racebot_carrier.kicad_pcb'
b=pcbnew.LoadBoard(F)
import re
def ses(b):
    t=open('r.ses').read(); t=t[t.index('(routes'):]
    res=float(re.search(r'resolution um (\d+)',t).group(1)); k=1000/res  # units -> nm
    toks=re.findall(r'"[^"]*"|[()]|[^\s()]+',t); pos=0
    def parse():
        nonlocal pos
        out=[]; pos+=1
        while toks[pos]!=')':
            if toks[pos]=='(' : out.append(parse())
            else: out.append(toks[pos].strip('"')); pos+=1
        pos+=1; return out
    tree=parse(); n=0
    net=[x for x in tree if x[0]=='network_out'][0]
    V=lambda x,y: pcbnew.VECTOR2I(round(float(x)*k),round(-float(y)*k))
    for e in net[1:]:
        o=b.FindNet(e[1])
        for w in e[2:]:
            if w[0]=='wire':
                p=w[1]; L=pcbnew.F_Cu if p[1]=='F.Cu' else pcbnew.B_Cu; c=p[3:]
                pts=[V(c[i],c[i+1]) for i in range(0,len(c),2)]
                for a,z in zip(pts,pts[1:]):
                    s=pcbnew.PCB_TRACK(b); s.SetStart(a); s.SetEnd(z); s.SetWidth(round(float(p[2])*k)); s.SetLayer(L); s.SetNet(o); b.Add(s); n+=1
            elif w[0]=='via':
                v=pcbnew.PCB_VIA(b); v.SetPosition(V(w[2],w[3])); v.SetWidth(FromMM(.8)); v.SetDrill(FromMM(.4)); v.SetNet(o); b.Add(v); n+=1
    return n
print('import',ses(b))
def via(x,y,n,d=.8,h=.4):
    v=pcbnew.PCB_VIA(b); v.SetPosition(VECTOR2I(FromMM(100+x),FromMM(60+y))); v.SetWidth(FromMM(d)); v.SetDrill(FromMM(h)); v.SetNet(b.FindNet(n)); b.Add(v)
import extra
for x,y,n in extra.V: via(x,y,n)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.BuildConnectivity(); pcbnew.SaveBoard(F,b)
def islands():
    """drop a GND via into every F.Cu GND patch that has no link to the ground on the back"""
    added=0; g=b.FindNet('GND').GetNetCode()
    fz=[z for z in b.Zones() if z.GetZoneName()=='GND_TOP'][0].GetFilledPolysList(pcbnew.F_Cu); bz=[z for z in b.Zones() if z.GetZoneName()=='GND_BOTTOM'][0].GetFilledPolysList(pcbnew.B_Cu)
    big=max(range(bz.OutlineCount()),key=lambda i:abs(bz.Outline(i).Area()))
    import math
    links=[p.GetPosition() for f in b.GetFootprints() for p in f.Pads() if p.GetNetCode()==g and p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH]+[v.GetPosition() for v in b.GetTracks() if v.GetClass()=='PCB_VIA' and v.GetNetCode()==g]
    links=[p for p in links if bz.Contains(p,big) or any(bz.Contains(VECTOR2I(int(p.x+R_*math.cos(q)),int(p.y+R_*math.sin(q))),big) for R_ in (700000,1300000,2300000) for q in [k*math.pi/4 for k in range(8)])]
    for i in range(fz.OutlineCount()):
        o=fz.Outline(i); bb=o.BBox(); inside=lambda x,y,r: all(o.PointInside(VECTOR2I(int(x+r*math.cos(a)),int(y+r*math.sin(a)))) and bz.Contains(VECTOR2I(int(x+r*math.cos(a)),int(y+r*math.sin(a))),big) for a in [k*math.pi/6 for k in range(12)])
        near=lambda p: any(o.PointInside(VECTOR2I(p.x+dx,p.y+dy)) for dx in (-1200000,0,1200000) for dy in (-1200000,0,1200000))
        if any(o.PointInside(VECTOR2I(int(p.x+R_*math.cos(a)),int(p.y+R_*math.sin(a)))) for p in links for R_ in (0,850000,1300000) for a in [k*math.pi/4 for k in range(8)] if o.BBox().GetWidth()>1e6) or abs(o.Area())<2e11: continue
        smd=[p for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD and p.IsOnLayer(pcbnew.F_Cu)]
        best=None; st=FromMM(.05)
        for x in range(bb.GetLeft(),bb.GetRight(),st):
            for y in range(bb.GetTop(),bb.GetBottom(),st):
                if inside(x,y,FromMM(.27)) and not any(p.GetBoundingBox().Contains(VECTOR2I(x,y)) for p in smd): best=(x,y); break
            if best: break
        print('patch',i,round(o.Area()/1e12,2),'mm2 via',best and (round(best[0]/1e6-100,2),round(best[1]/1e6-60,2)))
        if best: via(best[0]/1e6-100,best[1]/1e6-60,'GND',.5,.3); added+=1
    return added
if islands(): pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.BuildConnectivity(); pcbnew.SaveBoard(F,b)
print('unrouted',b.GetConnectivity().GetUnconnectedCount(False))
