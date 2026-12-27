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
print('unrouted',b.GetConnectivity().GetUnconnectedCount(False))
