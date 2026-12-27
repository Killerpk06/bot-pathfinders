# Adds the team crest to the back silkscreen. Copper is not touched.
import pcbnew,cv2,numpy as np,sys
F='racebot_carrier.kicad_pcb'; b=pcbnew.LoadBoard(F); OX,OY=100,60
CX,CY,WID=21.3,28.2,22.6     # centre and width in board mm
im=cv2.imread('logo.png',cv2.IMREAD_UNCHANGED); a=im[:,:,3].astype(float)/255*im[:,:,:3].mean(2)/255
U=4; a=cv2.resize(a,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC); m=(a>.45).astype(np.uint8)
s=WID/(im.shape[1]*U)        # mm per pixel
k=lambda mm: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(1,int(round(mm/s))|1),)*2)
m=cv2.dilate(m,k(.03))       # a touch bolder, so thin lines print
thin=(m.sum()-cv2.morphologyEx(m,cv2.MORPH_OPEN,k(.13)).sum())/m.sum(); print('width %.1f height %.1f mm, thinner than 0.13 mm: %.1f%%'%(WID,im.shape[0]*U*s,thin*100))
for d in list(b.GetDrawings()):
    if d.GetLayer()==pcbnew.B_SilkS and d.GetClass()=='PCB_SHAPE': b.Remove(d)
C,H=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); H=H[0]; hh,ww=m.shape; n=0
P=lambda q:(pcbnew.FromMM(float(OX+CX-(q[0]-ww/2)*s)),pcbnew.FromMM(float(OY+CY+(q[1]-hh/2)*s)))   # mirrored: reads right from the back
for i,c in enumerate(C):
    if H[i][3]!=-1 or cv2.contourArea(c)*s*s<.02: continue
    ps=pcbnew.SHAPE_POLY_SET(); ps.NewOutline()
    for q in cv2.approxPolyDP(c,.012/s,True)[:,0]: ps.Append(*P(q))
    j=H[i][2]
    while j!=-1:
        if cv2.contourArea(C[j])*s*s>.01:
            ps.NewHole()
            for q in cv2.approxPolyDP(C[j],.012/s,True)[:,0]: ps.Append(*P(q),-1,ps.HoleCount(0)-1)
        j=H[j][0]
    ps.Fracture(pcbnew.SHAPE_POLY_SET.PM_FAST)
    g=pcbnew.PCB_SHAPE(b); g.SetShape(pcbnew.SHAPE_T_POLY); g.SetPolyShape(ps); g.SetFilled(True); g.SetWidth(0); g.SetLayer(pcbnew.B_SilkS); b.Add(g); n+=1
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and 'racebot carrier' in d.GetText(): d.SetText('racebot carrier v4.4')
print('shapes',n); pcbnew.SaveBoard(F,b)
