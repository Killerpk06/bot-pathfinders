import pcbnew,re
t=open('n.net').read(); S={}
for blk in t.split('(net (code')[1:]:
    n=re.search(r'\(name "([^"]*)"',blk).group(1)
    for r,p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)',blk): S[(r,p)]=n
bad=0
for f in pcbnew.LoadBoard('racebot_carrier.kicad_pcb').GetFootprints():
    for p in f.Pads():
        k=(f.GetReference(),p.GetNumber()); n=p.GetNetname()
        if k[0][0]=='H' or not k[1]: continue
        s=S.get(k,''); nc=(not n or n.startswith('NC_'))
        if (nc and not s.startswith('unconnected')) or (not nc and s!=n): bad+=1; print(k,n,s)
print('mismatches',bad,'pins',len(S))
