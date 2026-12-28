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
        j=np.hypot(np.nan_to_num(gx[:-1]),np.nan_to_num(gy[:,:-1])); sel=j[far[:-1,:-1]&m[:-1,:-1]]; J=max(J,np.percentile(sel,99.5) if sel.size>20 else 0)
    print(f'{net:8s} {a}->{z} {I} A: {dv*1000:5.1f} mV  {dv*I:.2f} W  peak {J:.1f} A/mm (= {I/max(J,1e-6):.1f} mm of even copper)')
if __name__=='__main__':
    C=[('MR+',66.5,12.8,1),('MR-',66.5,24.2,1),('ML+',11.5,23.4,-1),('ML-',11.5,34.8,-1)]
    solve('BAT_IN',(18.8,8.8),(15.0,13.9),15)
    for nn_,x,y,s in C: solve('+BATT',(22.0,13.9),(x-7.65*s,y+3.81*s),15)
    for nn_,x,y,s in C: solve('GND',(11.6,8.8),(x-7.65*s,y-3.81*s),15)
    for nn_,x,y,s in C: solve(nn_,(x+2.6*s,y),(x+8.75*s,y+2.6),15)
    solve('+BATT',(22.0,13.9),(17.8,56.6),6); solve('GND',(11.6,8.8),(13.2,56.6),6); solve('GND',(22.4,56.6),(47.2,58.28),8); solve('VSERVO',(27.0,56.6),(50.5,55.74),8)
