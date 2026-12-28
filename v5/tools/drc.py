import pcbnew,json,collections,re
b=pcbnew.LoadBoard('/home/claude/rb52/racebot_carrier.kicad_pcb')
pcbnew.WriteDRCReport(b,'/home/claude/rb52/drc.rpt',pcbnew.EDA_UNITS_MILLIMETRES,True)
t=open('/home/claude/rb52/drc.rpt').read()
print(re.findall(r'\*\* Found.*',t)); print(collections.Counter(re.findall(r'^\[(.*?)\]',t,re.M)))
