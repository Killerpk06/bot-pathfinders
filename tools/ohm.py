# Copper check: resistor-grid solve of each high-current path, 2 oz copper
import re,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as la
src=open('width.py').read().split("v=mask(")[0]; exec(src); px=n
RS=1.72e-8/70e-6*1.0; q=5  # ohm/sq, pixel = 0.25 mm
def solve(net,a,z,I,layers=(0,31)):
    ms=[mask(net,l)[q//2::q,q//2::q]>0 for l in layers]; H,Wd=ms[0].shape
    idx=-np.ones((len(ms),H,Wd),int); k=0
    for i,m in enumerate(ms): c=m.sum(); idx[i][m]=np.arange(k,k+c); k+=c
    r,c,v=[],[],[]
    pass
    A=[]
    for i in range(len(ms)):
        for s0,s1 in (((slice(None,-1),slice(None)),(slice(1,None),slice(None))),((slice(None),slice(None,-1)),(slice(None),slice(1,None)))):
            p,n=idx[i][s0],idx[i][s1]; ok=(p>=0)&(n>=0); A.append((p[ok],n[ok],np.full(ok.sum(),1/RS)))
    if len(ms)==2:   # plated holes and vias join the layers
        pts=[]
        for f in b.GetFootprints():
            for p in f.Pads():
                if p.GetNetname()==net and p.GetDrillSize().x: pts.append(p.GetPosition())
        for t in b.GetTracks():
            if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()==net: pts.append(t.GetPosition())
        for p in pts:
            x,y=px(p); x//=q;y//=q
            if 0<=y<H and 0<=x<Wd and idx[0,y,x]>=0 and idx[1,y,x]>=0: A.append((np.array([idx[0,y,x]]),np.array([idx[1,y,x]]),np.array([2000.])))
    p=np.concatenate([x[0] for x in A]);nn=np.concatenate([x[1] for x in A]);g=np.concatenate([x[2] for x in A])
    L=sp.coo_matrix((np.r_[g,g,-g,-g],(np.r_[p,nn,p,nn],np.r_[p,nn,nn,p])),shape=(k,k)).tocsr()+sp.eye(k)*1e-9
    def nodes(P):
        yy,xx=np.mgrid[0:H,0:Wd]; d=np.hypot(xx*q/S-P[0],yy*q/S-P[1])<1.6; return np.concatenate([idx[i][d&(idx[i]>=0)] for i in range(len(ms))])
    B=np.zeros(k); na,nz=nodes(a),nodes(z); B[na]+=I/len(na); B[nz]-=I/len(nz)
    V=la.spsolve(L.tocsc(),B); dv=V[na].mean()-V[nz].mean()
    J=0
    for i,m in enumerate(ms):
        U=np.full((H,Wd),np.nan); U[m]=V[idx[i][m]]
        gx=np.abs(np.diff(U,axis=1))/RS/.25; gy=np.abs(np.diff(U,axis=0))/RS/.25
        yy,xx=np.mgrid[0:H,0:Wd]; far=(np.hypot(xx*q/S-a[0],yy*q/S-a[1])>3.4)&(np.hypot(xx*q/S-z[0],yy*q/S-z[1])>3.4)
        j=np.hypot(np.nan_to_num(gx[:-1]),np.nan_to_num(gy[:,:-1])); J=max(J,np.percentile(j[far[:-1,:-1]&m[:-1,:-1]],99.5))
    print(f'{net:8s} {a}->{z} {I} A: {dv*1000:5.1f} mV  {dv*I:.2f} W  peak {J:.1f} A/mm (= {I/J:.1f} mm of even copper)')
if __name__=='__main__':
    solve('BAT_IN',(47.8,10.2),(55.9,11.7),15); solve('+BATT',(48.9,19),(55.6,26.4),15); solve('+BATT',(48.9,19),(55.6,40.4),15)
    solve('GND',(40.6,10.2),(55.6,19.4),15); solve('GND',(40.6,10.2),(55.6,33.4),15)
    for m,x in (('MR',35.6),('ML',46.6)): solve(m+'+',(x,60.2),(x,73),15); solve(m+'-',(x+5.08,60.2),(x+5.08,73),15)
    solve('+BATT',(48.9,19),(28.6,82.6),6); solve('GND',(40.6,10.2),(34.6,82.6),6); solve('VSERVO',(40.6,82.6),(12,84.5),8)
