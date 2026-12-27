import pcbnew,json,collections,re
b=pcbnew.LoadBoard('racebot_carrier.kicad_pcb')
pcbnew.WriteDRCReport(b,'drc.rpt',pcbnew.EDA_UNITS_MILLIMETRES,True)
t=open('drc.rpt').read()
print(re.findall(r'\*\* Found.*',t)); print(collections.Counter(re.findall(r'^\[(.*?)\]',t,re.M)))
