"""Racebot carrier board, 78 x 52.5 mm, BTS7960 chips on board, 2 layers. Regenerates racebot_carrier.kicad_pcb."""
import pcbnew, sys
from pcbnew import VECTOR2I, FromMM, F_Cu, B_Cu
FP = '/usr/share/kicad/footprints/'
OX, OY = 100, 60          # board origin on the sheet
W, H = 78, 52.5
b = pcbnew.BOARD()
P = lambda x, y: VECTOR2I(FromMM(OX + x), FromMM(OY + y))
nets = {}
def net(n):
    if n not in nets:
        nets[n] = pcbnew.NETINFO_ITEM(b, n); b.Add(nets[n])
    return nets[n]
ds = b.GetDesignSettings()
ds.SetBoardThickness(FromMM(1.6))
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(FromMM(0.2)); nc.SetTrackWidth(FromMM(0.3))
nc.SetViaDiameter(FromMM(0.8)); nc.SetViaDrill(FromMM(0.4))

def text(s, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0, just=0, th=None):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size))); t.SetTextThickness(FromMM(th or size * .15))
    t.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T)); t.SetHorizJustify(just)
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t); return t
def line(x1, y1, x2, y2, layer=pcbnew.F_SilkS, w=.15):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(FromMM(w)); b.Add(s)
def box(x1, y1, x2, y2, layer=pcbnew.F_SilkS, w=.15):
    line(x1,y1,x2,y1,layer,w); line(x2,y1,x2,y2,layer,w); line(x2,y2,x1,y2,layer,w); line(x1,y2,x1,y1,layer,w)

def lib(l, n, ref, val, x, y, rot, pinnets, side='F', refpos=None):
    f = pcbnew.FootprintLoad(FP + l + '.pretty', n); f.SetReference(ref); f.SetValue(val)
    b.Add(f); f.SetPosition(P(x, y))
    if side == 'B': f.Flip(f.GetPosition(), False)
    f.SetOrientationDegrees(rot)
    for p in f.Pads():
        if p.GetNumber() in pinnets: p.SetNet(net(pinnets[p.GetNumber()]))
    f.Value().SetVisible(False)
    r = f.Reference(); r.SetTextSize(VECTOR2I(FromMM(.8), FromMM(.8))); r.SetTextThickness(FromMM(.12))
    if refpos: r.SetPosition(P(*refpos))
    else: r.SetVisible(False)
    return f
def custom(ref, val, pads, attr=pcbnew.FP_THROUGH_HOLE):
    """pads: (num, x, y, w, h, drill, net, shape)"""
    f = pcbnew.FOOTPRINT(b); f.SetReference(ref); f.SetValue(val); f.SetAttributes(attr)
    f.SetFPID(pcbnew.LIB_ID('racebot', val.replace(' ', '_')))
    f.SetPosition(P(pads[0][1], pads[0][2])); f.Reference().SetVisible(False); f.Value().SetVisible(False)
    b.Add(f)
    for num, x, y, w, h, d, n, shape in pads:
        p = pcbnew.PAD(f); p.SetNumber(str(num)); p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        p.SetShape({'o': pcbnew.PAD_SHAPE_CIRCLE, 'r': pcbnew.PAD_SHAPE_RECT, 'l': pcbnew.PAD_SHAPE_OVAL}[shape])
        p.SetSize(VECTOR2I(FromMM(w), FromMM(h))); p.SetDrillSize(VECTOR2I(FromMM(d), FromMM(d)))
        p.SetLayerSet(p.PTHMask()); p.SetPosition(P(x, y)); p.SetPos0(P(x, y) - f.GetPosition())
        if n: p.SetNet(net(n))
        f.Add(p)
    return f

# outline, 2 mm corners
R = 2
for a in [(R,0,W-R,0),(W,R,W,H-R),(W-R,H,R,H),(0,H-R,0,R)]: line(*a, layer=pcbnew.Edge_Cuts, w=.1)
import math
for cx, cy, a0 in [(R,R,180),(W-R,R,270),(W-R,H-R,0),(R,H-R,90)]:
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC)
    pt = lambda a: P(cx + R*math.cos(math.radians(a)), cy + R*math.sin(math.radians(a)))
    s.SetArcGeometry(pt(a0), pt(a0+45), pt(a0+90)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(.1)); b.Add(s)
for i, (x, y) in enumerate([(4,4),(74,4),(4,48.5),(74,48.5)], 1):
    custom(f'H{i}', 'M3 plated mounting hole', [('', x, y, 5.6, 5.6, 3.2, None, 'o')])
def trk(n, layer, w, *pts):
    for a, z in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*z)); t.SetWidth(FromMM(w)); t.SetLayer(layer); t.SetNet(net(n)); t.SetLocked(True); b.Add(t)
def via(x, y, n, d=.8, h=.4):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(FromMM(d)); v.SetDrill(FromMM(h)); v.SetNet(net(n)); v.SetLocked(True); b.Add(v)

# ---- ESP32 in the centre on two 15-pin female headers, USB flush with the top edge. Same GPIOs as v5.0 ----
right = ['+5V','GND','BTS_EN','IO12','IO14','SERVO4','L_LPWM','L_RPWM','R_RPWM','R_LPWM','IO35','IO34','IO39','IO36','EN']
left  = ['+3V3','GND','IO15','IO2','SERVO3','ELRS_TX','ELRS_RX','IO5','LED_R','LED_G','LED_B','RX0','TX0','SERVO2','SERVO1']
used = {'+3V3','+5V','GND','BTS_EN','L_LPWM','L_RPWM','R_RPWM','R_LPWM','ELRS_TX','ELRS_RX','LED_R','LED_G','LED_B','SERVO1','SERVO2','SERVO3','SERVO4'}
CX = 39.0; Y0 = 10.0; XR = CX + 12.7; XL = CX - 12.7
pads = [(i+1, XL, Y0 + 2.54*i, 1.7, 1.7, 1.02, left[i] if left[i] in used else None, 'r' if i == 0 else 'o') for i in range(15)]
pads += [(30-i, XR, Y0 + 2.54*i, 1.7, 1.7, 1.02, right[i] if right[i] in used else None, 'o') for i in range(15)]
U1 = custom('U1', 'ESP32-DEVKIT-V1', pads); U1.SetFPID(pcbnew.LIB_ID('racebot', 'MODULE_ESP32_DEVKIT_V1'))
line(CX-14.2,.6,CX-14.2,51.0); line(CX+14.2,.6,CX+14.2,51.0); line(CX-14.2,51.0,CX+14.2,51.0)

C08 = ('Capacitor_SMD', 'C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'); C12 = ('Capacitor_SMD', 'C_1206_3216Metric_Pad1.33x1.80mm_HandSolder')
R8 = ('Resistor_SMD', 'R_0805_2012Metric_Pad1.20x1.40mm_HandSolder')
# ---- battery, switch ----
lib('Connector_AMASS', 'AMASS_XT60PW-M_1x02_P7.20mm_Horizontal', 'J1', 'XT60PW-M', 11.6, 8.8, 0, {'1':'GND','2':'BAT_IN'})
custom('SW1', 'POWER SWITCH', [(1, 15.0, 13.9, 4.6, 4.6, 2.6, 'BAT_IN', 'o'), (2, 22.0, 13.9, 4.6, 4.6, 2.6, '+BATT', 'o')])

# ---- four BTS7960B half bridges: right motors on the right edge, left motors on the left edge ----
# pin 1 GND, 2 IN (10k in series), 3 INH, 4+8 OUT, 5 SR (10k to GND), 6 IS (10k to GND), 7 VS (470 nF to GND at the pins)
CH = [('MR+',66.5,12.8,1),('MR-',66.5,24.2,1),('ML+',11.5,23.4,-1),('ML-',11.5,34.8,-1)]
for k, (out, X, Y, s) in enumerate(CH, 1):
    r = 0 if s == 1 else 180; at = lambda dx, dy: (X + s*dx, Y + s*dy)
    lib('Package_TO_SOT_SMD', 'TO-263-7_TabPin8', f'Q{k}', 'BTS7960B', X, Y, r, {'1':'GND','2':f'IN{k}','3':'BTS_INH','4':out,'5':f'SR{k}','6':f'IS{k}','7':'+BATT','8':out})
    lib(*R8, f'R{10+k}', '10k SR', *at(-6.85,.75), 180-r, {'1':f'SR{k}','2':'GND'}, side='B')
    lib(*R8, f'R{14+k}', '10k IS', *at(-6.85,2.75), 180-r, {'1':f'IS{k}','2':'GND'}, side='B')
    lib(*C08, f'C{10+k}', '470nF 50V X7R', *at(-9.95,5.75), r, {'1':'+BATT','2':'GND'})
    custom(f'J{10+k}', 'MOTOR PADS '+out, [(j+1, X+s*8.75, Y+d, 3.9, 3.9, 1.6, out, 'o') for j, d in enumerate((-2.6, 2.6))])
    trk(f'IN{k}', F_Cu, .3, at(-5.75,-2.54), at(-3.85,-2.54)); via(*at(-3.85,-2.54), f'IN{k}', .6, .3)
    trk('BTS_INH', F_Cu, .3, at(-5.75,-1.27), at(-4.65,-1.27)); via(*at(-4.65,-1.27), 'BTS_INH', .6, .3)
    via(*at(-5.85,1.27), f'SR{k}', .6, .3); via(*at(-5.85,2.54), f'IS{k}', .6, .3); [via(*at(dx,-3.65), 'GND', .6, .3) for dx in (-5.8,-6.7,-7.6,-8.5,-9.4)]
    trk(out, F_Cu, .8, at(-6.4,0), at(-3.0,0))
    for vx in (-7.75,-6.75,-5.75):
        for vy in ((5.45,6.45) if k in (1,4) else (4.95,5.85)): via(*at(vx,vy), 'GND')
    for vx in (-1.25,1.15,3.65,5.65):
        for vy in (-4.2,-1.4,1.4,4.2): via(*at(vx,vy), out, .6, .3)
for q in [(58.0,7.3),(59.5,7.3),(61.0,7.3),(58.8,33.8),(60.4,33.8),(62.0,33.8),(63.6,33.8),(59.8,39.1),(64.0,38.4),(18.6,46.0),(20.6,46.0),(22.6,46.0),(9.0,13.0),(9.0,15.0),(39,51.3),(30,51.3),(48,51.3)]: via(*q, 'GND')
for x in (63.2,64.4,65.6): via(x, 43.12, 'GND', .6, .3)
# gate signals: under the ESP32, out between its pins on the back, then up the lane beside each tab
trk('IN2', B_Cu, .25, (50.28,34.13),(53.0,34.13),(54.93,32.2),(62.05,32.2),(62.65,31.6),(62.65,21.66))
trk('IN1', B_Cu, .25, (50.28,36.67),(53.0,36.67),(56.87,32.8),(62.7,32.8),(63.3,32.2),(63.3,10.91),(62.65,10.26))
trk('BTS_INH', B_Cu, .25, (50.28,31.59),(61.25,31.59),(61.85,30.99),(61.85,11.53))
trk('BTS_INH', B_Cu, .25, (27.72,39.21),(16.75,39.21),(16.15,38.61),(16.15,24.67))
trk('IN4', B_Cu, .25, (27.72,41.75),(15.95,41.75),(15.35,41.15),(15.35,37.34))
trk('IN3', B_Cu, .25, (27.72,44.29),(15.3,44.29),(14.7,43.69),(14.7,26.59),(15.35,25.94))
for n, x, y in [('IN2',50.28,34.13),('IN1',50.28,36.67),('BTS_INH',50.28,31.59),('BTS_INH',27.72,39.21),('IN4',27.72,41.75),('IN3',27.72,44.29)]: via(x, y, n, .6, .3)
for n, x, y in [('IN2',49.1,34.13),('IN1',49.1,36.67),('BTS_INH',28.9,39.21),('IN4',28.9,41.75),('IN3',28.9,44.29)]: trk(n, F_Cu, .3, (x,y), (50.28 if x > 39 else 27.72, y))
for ref, val, x, y, r, a, z in [('R4','10k IN',48.1,36.67,0,'BUF1','IN1'),('R5','10k IN',48.1,34.13,0,'BUF2','IN2'),('R6','10k IN',29.9,44.29,180,'BUF3','IN3'),('R7','10k IN',29.9,41.75,180,'BUF4','IN4'),('R8','1k INH',29.9,39.21,180,'BUF_EN','BTS_INH'),
    ('R23','30k pull down',48.1,39.2,180,'GND','BTS_EN'),('R19','30k pull down',48.1,41.7,180,'GND','L_LPWM'),('R20','30k pull down',48.1,44.2,180,'GND','L_RPWM'),('R22','30k pull down',29.9,36.6,0,'GND','R_LPWM'),('R21','30k pull down',29.9,46.8,0,'GND','R_RPWM')]:
    lib(*R8, ref, val, x, y, r, {'1':a,'2':z})
trk('LED_R', F_Cu, .3, (26.3,30.32),(22.4,34.22),(22.4,38.9),(19.7,41.6),(16.0,41.6))
trk('LED_G', F_Cu, .3, (26.3,32.86),(23.0,36.16),(23.0,40.0),(19.6,43.4),(16.0,43.4))
trk('LED_B', F_Cu, .3, (26.3,35.4),(24.9,35.4),(23.6,36.7),(23.6,41.1),(19.5,45.2),(16.0,45.2))
trk('+5V', B_Cu, .5, (10.0,48.6),(11.7,50.3),(36.0,50.3),(38.0,48.3)); via(38.0, 48.3, '+5V'); trk('+5V', F_Cu, .5, (38.0,48.3),(38.0,33.44),(37.56,33.0))
trk('ELRS_RX', F_Cu, .3, (26.3,25.24),(27.72,26.66),(27.72,36.3),(27.35,36.67),(25.1,36.67),(24.2,37.57),(24.2,46.9),(22.5,48.6),(17.5,48.6))
trk('ELRS_TX', B_Cu, .3, (26.3,22.7),(28.3,24.7),(28.3,33.3),(27.47,34.13),(25.3,34.13),(24.6,34.83),(24.6,37.8),(24.9,38.1)); via(24.9, 38.1, 'ELRS_TX', .6, .3)
trk('ELRS_TX', F_Cu, .3, (24.9,38.1),(24.9,49.5),(24.2,50.2),(16.6,50.2),(15.0,48.6))
# servo signals
trk('SERVO4', B_Cu, .25, (50.4,39.21),(53.0,39.21),(53.79,40.0),(63.9,40.0),(66.2,37.7),(66.2,34.0),(68.6,31.6))
trk('SERVO3', B_Cu, .25, (49.6,41.75),(52.8,41.75),(53.75,40.8),(65.45,40.8),(66.75,39.5),(66.75,36.75),(68.6,34.9))
trk('SERVO2', B_Cu, .25, (26.3,43.02),(48.3,43.02),(49.57,44.29),(52.4,44.29),(53.0,43.69),(53.0,42.2),(53.6,41.6),(66.23,41.6),(67.35,40.48),(67.35,39.45),(68.6,38.2))
trk('SERVO1', B_Cu, .25, (26.3,45.56),(48.3,45.56),(49.57,46.83),(52.9,46.83),(53.5,46.23),(53.5,43.0),(54.1,42.4),(67.7,42.4),(68.6,41.5))
lib('Capacitor_THT', 'CP_Radial_D10.0mm_P5.00mm', 'C1', '470uF 25V battery bulk', 57.1, 38.0, 0, {'1':'+BATT','2':'GND'})

# ---- MP1584 module under the ESP32 ----
MX, MY = 30.5, 9.4     # 17 wide, 22 tall
custom('U2', 'MP1584EN module set to 5V', [(1, MX+14.8, MY+2.0, 3.4, 3.4, 1.2, '+BATT', 'r'), (2, MX+2.2, MY+2.0, 3.4, 3.4, 1.2, 'GND', 'o'),
    (3, MX+14.8, MY+20.0, 3.4, 3.4, 1.2, '+5V', 'r'), (4, MX+2.2, MY+20.0, 3.4, 3.4, 1.2, 'GND', 'o')])
u2 = [f for f in b.GetFootprints() if f.GetReference() == 'U2'][0]
for num, s_, y, n in [(1,1,MY+2.0,'+BATT'),(2,-1,MY+2.0,'GND'),(3,1,MY+20.0,'+5V'),(4,-1,MY+20.0,'GND')]:   # top side tongues, 2.3 mm past the module edge
    x0, x1 = (MX+14.8, MX+19.3) if s_ == 1 else (MX-2.3, MX+2.2)
    p = pcbnew.PAD(u2); p.SetNumber(str(num)); p.SetAttribute(pcbnew.PAD_ATTRIB_SMD); p.SetShape(pcbnew.PAD_SHAPE_RECT)
    p.SetLayerSet(pcbnew.LSET(pcbnew.F_Cu).AddLayer(pcbnew.F_Mask)); p.SetSize(VECTOR2I(FromMM(x1-x0), FromMM(3.4)))
    p.SetPosition(P((x0+x1)/2, y)); p.SetPos0(P((x0+x1)/2, y) - u2.GetPosition()); p.SetNet(net(n)); u2.Add(p)
trk('+BATT', F_Cu, 1.5, (MX+14.8,MY+2.0),(MX+14.8,7.0))
lib(*C12, 'C3', '10uF 25V X7R', 36.0, 33.0, 0, {'1':'GND','2':'+5V'}); lib(*C08, 'C4', '100nF 50V X7R', 29.9, 33.0, 0, {'1':'GND','2':'+5V'})
# ---- 74HC244 buffer as on the IBT-2 module, on 3.3 V. Pads fit both the 5.3 mm and the 7.5 mm wide 20-pin body ----
UX, UY = 39.0, 41.0
f = lib('Package_SO', 'SOIC-20W_7.5x12.8mm_P1.27mm', 'U3', '74HC244', UX, UY, 0, {'1':'GND','19':'GND','10':'GND','20':'+3V3',
    '2':'R_LPWM','18':'BUF2','4':'R_RPWM','16':'BUF1','6':'GND','8':'GND','17':'BTS_EN','3':'BUF_EN','15':'L_LPWM','5':'BUF4','13':'L_RPWM','7':'BUF3','11':'GND'})
for p in f.Pads():
    sx = -1 if int(p.GetNumber()) < 11 else 1
    p.SetSize(VECTOR2I(FromMM(2.8), FromMM(.6))); p.SetPos0(VECTOR2I(FromMM(sx*4.3), p.GetPos0().y)); p.SetPosition(VECTOR2I(FromMM(OX+UX+sx*4.3), p.GetPosition().y))
trk('GND', F_Cu, .3, (35.6,41.635),(36.6,41.635),(36.6,46.715),(35.6,46.715)); trk('GND', F_Cu, .3, (35.6,44.175),(36.6,44.175))
trk('GND', F_Cu, .4, (42.4,36.555),(41.4,36.555),(40.96,36.115),(40.96,33.0),(40.96,31.4)); via(40.96, 31.4, 'GND', .6, .3)
lib(*C08, 'C5', '100nF 50V X7R', 42.0, 33.0, 0, {'1':'GND','2':'+3V3'})

# ---- ELRS, LED, servos, servo buck ----
lib('Connector_JST', 'JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical', 'J5', 'ELRS JST-XH 4P', 10.0, 48.6, 0, {'1':'+5V','2':'GND','3':'ELRS_TX','4':'ELRS_RX'})
custom('D1', 'RGB LED 5mm common cathode', [(k+1, 3.6+2.3*k, 43.3, 1.6, 2.2, 0.95, n, 'r' if k == 0 else 'l') for k, n in enumerate(['K_R','GND','K_G','K_B'])])
for ref, val, y, a, c in [('R1','220',41.6,'LED_R','K_R'),('R2','100',43.4,'LED_G','K_G'),('R3','100',45.2,'LED_B','K_B')]:
    lib(*R8, ref, val, 15.0, y, 0, {'1':c,'2':a})
BU = [(1,56.0,45.3,'+BATT','r'),(2,56.0,49.7,'GND','o'),(3,60.6,45.3,'VSERVO','r'),(4,60.6,49.7,'GND','o')]
custom('J9', 'SERVO BUCK (on arm)', [(n, x, y, 3.9, 3.9, 2.2, m, sh) for n, x, y, m, sh in BU])
custom('J10', 'SERVOS 1-4', [(3*c+w+1, 68.6+2.54*w, 41.5-3.3*c, 1.75, 1.75, 1.05, n, 'o') for c in range(4) for w, n in enumerate([f'SERVO{c+1}', 'VSERVO', 'GND'])])
lib('Capacitor_THT', 'CP_Radial_D8.0mm_P3.50mm', 'C2', '1000uF 10V servo rail', 65.25, 47.2, 0, {'1':'VSERVO','2':'GND'})

# ---- silkscreen ----
text('USB THIS EDGE', 39, 2.0, .9); text('ESP32 on headers', 39, 48.6, .85); text('ANTENNA', 39, 50.0, .8); text('74HC244', 39, 41, .9, rot=90)
box(MX, MY, MX+17, MY+22); text('MP1584', MX+8.5, MY+9.5, 1.2); text('set to 5V', MX+8.5, MY+11.6, 1.0)
text('IN+', MX+11.4, MY+2.0, .8); text('IN-', MX+5.5, MY+2.0, .8); text('5V', MX+11.9, MY+20.0, .8); text('GND', MX+5.6, MY+20.0, .8)
for (o, X, Y, s_), t in zip(CH, ['R+','R-','L+','L-']): text(t, X+s_*8.75, Y, .7)
text('SWITCH', 13.6, 17.0, .8)
[text(t, 20.7, 47.3+1.25*k, .8, just=-1) for k, t in enumerate(('1 5V','2 G','3 TX','4 RX'))]
text('BAT+', 55.1, 42.6, .8)
text('SERVO+', 64.7, 42.5, .8); text('-', 58.3, 49.7, 1.0)
for c in range(4): text(f'S{c+1}', 75.9, 41.5-3.3*c, .8)
for w, t in enumerate(['S','+','-']): text(t, 68.6+2.54*w, 42.95, .7)
for k, t in enumerate(['R','-','G','B']): text(t, 3.6+2.3*k, 41.4, .8)
text('racebot v5.2', 39, 7.9, 1.0, pcbnew.B_SilkS); text('XT60  3S ONLY', 15.2, 5.6, .8, pcbnew.B_SilkS)
for (o, X, Y, s_), t in zip(CH, ['RIGHT +','RIGHT -','LEFT +','LEFT -']): text(t, X+s_*1.6, Y, 1.0, pcbnew.B_SilkS)
text('ARM BUCK', 58.3, 42.2, .8, pcbnew.B_SilkS)
for f in b.GetFootprints():
    r = f.GetReference()
    for p in f.Pads():
        if (r in ('C3','R19','R20','R21','R22','R23','C2') and p.GetNetname() == 'GND') or r[0] == 'Q' or r in ('J9','C1','SW1','J1','C11','C12','C13','C14') or p.GetNetname() == 'VSERVO' or (r in ('C4','C5','U3','J5') and p.GetNetname() == 'GND'): p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
def zone(n, layer, pts, prio=0, solid=True, name=''):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net(n)); z.SetAssignedPriority(prio); z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for x, y in pts: o.Append(FromMM(OX+x), FromMM(OY+y))
    z.SetLocalClearance(FromMM(.25)); z.SetMinThickness(FromMM(.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(FromMM(.35)); z.SetThermalReliefSpokeWidth(FromMM(.8))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z); return z
def keep(layer, x1, y1, x2, y2):
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayer(layer); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
    z.SetDoNotAllowCopperPour(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    o = z.Outline(); o.NewOutline()
    for x, y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]: o.Append(FromMM(OX+x), FromMM(OY+y))
    b.Add(z)
if '--dsn' in sys.argv:   # routing fences only: keep signals off the battery and ground paths
    keep(F_Cu, 19.4, .5, 56.4, 8.8); keep(F_Cu, 21.6, 8.8, 25.3, 31.6); keep(F_Cu, 52.7, 8.8, 56.4, 47.4); keep(F_Cu, 58.2, 43.2, 72.5, 49.0); keep(F_Cu, 69.7, 30.5, 72.5, 45.0)
    keep(F_Cu, 56.4, 7.0, 77.5, 30.2); keep(F_Cu, .5, 17.6, 21.6, 40.4); keep(B_Cu, 63.6, 7.0, 77.5, 30.0); keep(B_Cu, .5, 17.6, 14.4, 40.4)
    keep(B_Cu, 7.5, .5, 62.0, 8.8); keep(B_Cu, 16.6, 9.0, 25.3, 38.7); keep(B_Cu, 52.7, 8.8, 61.4, 31.1); keep(B_Cu, 53.9, 42.8, 72.0, 52.4); keep(B_Cu, 57.4, 33.2, 65.8, 39.6)
E = .5
R4 = lambda x1,y1,x2,y2: [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
zone('BAT_IN', F_Cu, [(14.2,5.2),(21.1,5.2),(21.1,11.2),(19.2,11.2),(19.2,16.4),(12.6,16.4),(12.6,11.4),(14.2,11.4)], 7, True, 'BAT_IN')
fr = lambda y: [(56.3,y+3.35),(61.4,y+3.35),(61.4,y+4.3),(56.3,y+4.3)]
fl = lambda y: [(21.7,y-3.35),(16.6,y-3.35),(16.6,y-4.3),(21.7,y-4.3)]
zone('+BATT', F_Cu, [(21.4,E+.1),(56.3,E+.1)]+fr(12.8)+fr(24.2)+[(56.3,35.0),(58.35,35.0),(58.35,47.4),(52.8,47.4),(52.8,8.7),(25.2,8.7),(25.2,31.45)]+fl(34.8)+fl(23.4)+[(21.7,16.4),(19.5,16.4),(19.5,11.5),(21.4,11.5)], 5, True, 'BATT_BUS')
for (out, X, Y, s_) in CH:
    q = lambda pts: [(X+s_*dx if abs(dx) < 90 else (W-E if s_ == 1 else E), Y+s_*dy) for dx, dy in pts]
    zone(out, F_Cu, q([(-5.35,-.45),(-3.45,-.45),(-3.45,-5.55),(99,-5.55),(99,5.55),(-3.45,5.55),(-3.45,.45),(-5.35,.45)]), 6, True, out)
    zone(out, B_Cu, q([(-1.85,-5.55),(99,-5.55),(99,5.55),(-1.85,5.55)]), 6, True, out+'_B')
zone('VSERVO', F_Cu, [(58.6,43.3),(62.6,43.3),(62.6,43.75),(69.8,43.75),(69.8,30.6),(72.45,30.6),(72.45,44.9),(70.2,46.4),(67.2,46.4),(67.2,49.0),(63.2,49.0),(62.6,47.4),(58.6,47.4)], 6, True, 'VSERVO')
zone('GND', B_Cu, R4(E,E,W-E,H-E), 0, False, 'GND_BOTTOM'); zone('GND', F_Cu, R4(E,E,W-E,H-E), 0, False, 'GND_TOP')
b.BuildConnectivity()
pcbnew.SaveBoard('/home/claude/rb52/racebot_carrier.kicad_pcb', b)
if '--dsn' in sys.argv:
    print('dsn', pcbnew.ExportSpecctraDSN(b, '/home/claude/rb52/r.dsn'))
    import re
    t = open('/home/claude/rb52/r.dsn').read(); i = t.index('(class kicad_default'); j = t.index('(circuit', i)
    names = t[i:j]; wide = [n for n in ('+5V','+3V3') if re.search(r'(?<=\s)"?'+re.escape(n)+r'"?(?=\s)', names)]
    for n in wide: names = re.sub(r'(?<=\s)"?'+re.escape(n)+r'"?(?=\s)', '', names, count=1)
    k = t.index('(rule', j); d = 0; e = i
    while True:
        d += {'(':1, ')':-1}.get(t[e], 0); e += 1
        if d == 0: break
    tail = t[j:e]; t = t[:i] + names + tail + '\n    (class power "" ' + ' '.join(wide) + ' ' + re.sub(r'\(width \d+(\.\d+)?\)', '(width 500)', tail) + t[e:]
    open('/home/claude/rb52/r.dsn','w').write(t); print('wide', wide)
