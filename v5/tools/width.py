import pcbnew,numpy as np,cv2
b=pcbnew.LoadBoard('/home/claude/rb52/racebot_carrier.kicad_pcb'); S=20
n=lambda p:[round((pcbnew.ToMM(p.x)-100)*S),round((pcbnew.ToMM(p.y)-60)*S)]
def mask(net,layer):
    im=np.zeros((60*S,90*S),np.uint8)
    for z in b.Zones():
        if z.GetNetname()==net and z.IsOnLayer(layer):
            ps=z.GetFilledPolysList(layer)
            for i in range(ps.OutlineCount()):
                o=ps.Outline(i); cv2.fillPoly(im,[np.array([n(o.CPoint(k)) for k in range(o.PointCount())])],255)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(layer) and p.GetNetname()==net:
                bb=p.GetBoundingBox(); cv2.rectangle(im,n(bb.GetOrigin()),n(bb.GetEnd()),255,-1)
    return im
def width(im,a,z):
    lo,hi=0,20
    for _ in range(9):
        w=(lo+hi)/2; k=max(1,round(w*S)); e=cv2.erode(im,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))); l=cv2.connectedComponents(e)[1]
        def near(P):
            r=round((w/2+2)*S); x,y=round(P[0]*S),round(P[1]*S); return set(np.unique(l[max(0,y-r):y+r,max(0,x-r):x+r]))-{0}
        lo,hi=(w,hi) if near(a)&near(z) else (lo,w)
    return round(lo,1)
v=mask('BAT_IN',0); p=mask('+BATT',0); g=mask('GND',31); vs=mask('VSERVO',0); pb=mask('+BATT',31)
print('battery+ to switch',width(v,(47.8,10.2),(55.9,11.7)))
print('switch to right BTS',width(p,(48.9,19),(55.6,26.4)),'left BTS',width(p,(48.9,19),(55.6,40.4)),'to arm vias',width(p,(48.9,19),(57.4,77.9)),'bottom to arm',width(pb,(57.4,78),(28.6,82.6)))
print('minus to right BTS',width(g,(40.6,10.2),(55.6,19.4)),'left BTS',width(g,(40.6,10.2),(55.6,33.4)),'arm gnd',width(g,(40.6,10.2),(34.6,82.6)))
print('servo rail',width(vs,(40.6,82.6),(12,84.5)))
for m in ('MR','ML'): print(m,[width(mask(m+s,l),((35.6 if m=='MR' else 46.6)+(5.08 if s=='-' else 0),60.2),((35.6 if m=='MR' else 46.6)+(5.08 if s=='-' else 0),73)) for s in '+-' for l in (0,31)])
