"""Racebot carrier board, 60 x 60 mm, 2 layers. Regenerates racebot_carrier.kicad_pcb."""
import pcbnew, sys
from pcbnew import VECTOR2I, FromMM, F_Cu, B_Cu
FP = '/usr/share/kicad/footprints/'
OX, OY = 100, 60          # board origin on the sheet
W, H = 60, 90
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
nc.SetClearance(FromMM(0.25)); nc.SetTrackWidth(FromMM(0.8))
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
for i, (x, y) in enumerate([(4,4),(56,4),(4,86),(56,86)], 1):
    # plated, with a copper ring on both sides; no net, so the steel chassis stays isolated from the battery
    custom(f'H{i}', 'M3 plated mounting hole', [('', x, y, 5.6, 5.6, 3.2, None, 'o')])

# ---- ESP32 DevKit V1 30-pin. Antenna toward y=60, USB toward y=0 ----
right = ['+5V','GND','IO13','IO12','IO14','SERVO4','L_LPWM','L_RPWM','R_RPWM','R_LPWM','IO35','IO34','IO39','IO36','EN']
left  = ['+3V3','GND','IO15','IO2','SERVO3','ELRS_TX','ELRS_RX','IO5','LED_R','LED_G','LED_B','RX0','TX0','SERVO2','SERVO1']
used = {'+5V','GND','L_LPWM','L_RPWM','R_RPWM','R_LPWM','ELRS_TX','ELRS_RX','LED_R','LED_G','LED_B','SERVO1','SERVO2','SERVO3','SERVO4'}
# Footprint from SnapEDA ESP32-DEVKIT-V1 (MODULE_ESP32_DEVKIT_V1): rows 25.4 mm apart, 2.0 mm pads, 1.02 mm holes.
# Pin 1 = 3V3 at the USB end on the left, down to 15 = D23; 16 = EN at the antenna end on the right, up to 30 = VIN.
Y0 = 12.2; XR = 34.0; XL = XR - 25.4; CX = (XL + XR) / 2; CY = Y0 + 15.515
pads = []
for i in range(15):
    n = left[i]; pads.append((i+1, XL, Y0 + 2.54*i, 2.0, 2.0, 1.02, n if n in used else None, 'r' if i == 0 else 'o'))
for i in range(15):
    n = right[i]; pads.append((30-i, XR, Y0 + 2.54*i, 2.0, 2.0, 1.02, n if n in used else None, 'o'))
U1 = custom('U1', 'ESP32-DEVKIT-V1', pads)
U1.SetFPID(pcbnew.LIB_ID('racebot', 'MODULE_ESP32_DEVKIT_V1'))
for hx, hy in [(-12.28,-23.475),(12.23,-23.475),(-12.28,23.475),(12.23,23.475)]:
    p = pcbnew.PAD(U1); p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(VECTOR2I(FromMM(3), FromMM(3))); p.SetDrillSize(VECTOR2I(FromMM(3), FromMM(3))); p.SetLayerSet(p.UnplatedHoleMask())
    p.SetPosition(P(CX+hx, CY+hy)); p.SetPos0(P(CX+hx, CY+hy) - U1.GetPosition()); U1.Add(p)

# ---- power: XT60 + -> switch pads -> BTS modules and 5V regulator ----
C1206 = ('Capacitor_SMD', 'C_1206_3216Metric_Pad1.33x1.80mm_HandSolder')
lib('Connector_AMASS', 'AMASS_XT60PW-M_1x02_P7.20mm_Horizontal', 'J1', 'XT60PW-M', 40.6, 10.2, 0, {'1':'GND','2':'BAT_IN'})
custom('SW1', 'POWER SWITCH', [(1, 55.9, 11.7, 4.8, 4.8, 2.6, 'BAT_IN', 'o'), (2, 48.9, 19.0, 4.8, 4.8, 2.6, '+BATT', 'o')])
bp = []
for i, n in enumerate(['GND','+BATT','GND','+BATT']):
    bp.append((i+1, 55.6, 19.4 + 7*i, 5.6, 5.6, 2.8, n, 'r' if n == '+BATT' else 'o'))
custom('J2', 'BTS power 14AWG', bp)
lib('Capacitor_THT', 'CP_Radial_D10.0mm_P5.00mm', 'C1', '470uF 25V battery bulk', 46.4, 31.5, 180, {'1':'+BATT','2':'GND'})
# MP1584 module 22 x 17, lies flat on the board, joined at its four corners
MX, MY = 1.3, 59.4
custom('U2', 'MP1584EN module set to 5V', [(1, MX+2.0, MY+2.2, 3.6, 3.6, 1.2, '+BATT', 'r'), (2, MX+2.0, MY+14.8, 3.6, 3.6, 1.2, 'GND', 'o'),
    (3, MX+20.0, MY+2.2, 3.6, 3.6, 1.2, '+5V', 'r'), (4, MX+20.0, MY+14.8, 3.6, 3.6, 1.2, 'GND', 'o')])
# motor terminals: one BTS output feeds two motors. 5.08 mm pairs, so screw terminals or bare wire both fit
MR = [('J7', 'RIGHT', 35.6, 'MR'), ('J8', 'LEFT', 46.6, 'ML')]
for ref, val, x, n in MR:
    custom(ref, val+' BTS OUT + 2 MOTORS', [(2*k+q+1, x+5.08*q, 60.2+6.4*k, 4.2, 4.2, 1.6, n+('-' if q else '+'), 'o' if q else 'r') for k in range(3) for q in range(2)])
# servo buck module lives on the arm: battery out, servo voltage back
custom('J9', 'SERVO BUCK (on arm)', [(k+1, 28.6+6.0*k, 82.6, 4.8, 4.8, 2.2, n, 'r' if n != 'GND' else 'o') for k, n in enumerate(['+BATT','GND','VSERVO','GND'])])
custom('J10', 'SERVOS 1-4', [(3*c+w+1, 10.2+3.4*c, 82.0+2.54*w, 1.75, 1.75, 1.05, n, 'o') for c in range(4) for w, n in enumerate([f'SERVO{c+1}', 'VSERVO', 'GND'])])
lib('Capacitor_THT', 'CP_Radial_D8.0mm_P3.50mm', 'C2', '1000uF 10V servo rail', 28.4, 68.6, 270, {'1':'VSERVO','2':'GND'})

# ---- BTS7960 signal headers: 5V GND EN RPWM LPWM ----
for ref, val, y, s in [('J3','BTS RIGHT', 46.6,'R'), ('J4','BTS LEFT', 52.4,'L')]:
    custom(ref, val, [(k+1, 39.6 + 2.54*k, y, 1.7, 1.9, 1.0, n, 'r' if k == 0 else 'o') for k, n in
        enumerate(['+5V', 'GND', '+5V', s+'_RPWM', s+'_LPWM'])])

# ---- ELRS: 4-pin JST-XH, and the RGB status LED (common cathode) ----
lib('Connector_JST', 'JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical', 'J5', 'ELRS JST-XH 4P', 3.8, 21.4, 270, {'1':'+5V','2':'GND','3':'ELRS_TX','4':'ELRS_RX'})
custom('D1', 'RGB LED 5mm common cathode', [(k+1, 3.4, 38.0+2.3*k, 2.2, 1.6, 0.95, n, 'r' if k == 0 else 'l') for k, n in enumerate(['K_R','GND','K_G','K_B'])])
R8 = ('Resistor_SMD', 'R_0805_2012Metric_Pad1.20x1.40mm_HandSolder')
for ref, val, y, a, c in [('R1','220',33.0,'LED_R','K_R'),('R2','100',35.8,'LED_G','K_G'),('R3','100',38.6,'LED_B','K_B')]:
    lib(*R8, ref, val, 16.0, y, 180, {'1':a,'2':c}, refpos=(19.4, y))

# ceramic capacitors at the ESP32 5V pin: 10 uF and 100 nF, under the module
lib(*C1206, 'C3', '10uF 25V X7R', 30.4, 13.5, 270, {'1':'+5V','2':'GND'})
lib('Capacitor_SMD', 'C_0805_2012Metric_Pad1.18x1.45mm_HandSolder', 'C4', '100nF 50V X7R', 27.0, 11.9, 270, {'1':'+5V','2':'GND'})
text('C4', 27.0, 9.3, .8); text('C3', 30.4, 10.1, .8)

# ---- silkscreen ----
line(CX-14.28,7.4,CX-14.28,CY+25.475); line(CX-14.28,CY+25.475,CX+14.23,CY+25.475); line(CX+14.23,CY+25.475,CX+14.23,CY-25.475); line(7.6,CY-25.475,CX+14.23,CY-25.475)
text('ESP32 30-pin', 21, 22, 1.3); text('USB THIS END', 21, 7, 1.1); text('ANTENNA THIS END', 21, 51, 1.1)
text('PATHFINDERS', 21, 15.5, 1.5, th=.25); text('racebot carrier v4.3', 21, 18.6, 1.0)
for k, n in enumerate(['-','+','-','+']): text(n, 51.6, 19.4+7*k+(1.6 if k else 1.9), 1.5, th=.25)
text('SWITCH', 48.9, 15.6, .9); text('SWITCH', 51.0, 13.6, .9, pcbnew.B_SilkS)
text('RIGHT', 55.4, 46.6, .9); text('LEFT', 54.9, 50.6, .9)
for k, n in enumerate(['5V','G','EN','RP','LP']): text(n, 39.6+2.54*k, 49.5, .8)
for k, n in enumerate(['5V','G','TX','RX']):
    text(n, 6.0 if k > 1 else 6.0, 21.4+2.5*k, .8, pcbnew.B_SilkS)
text('ELRS', 3.4, 17.2, 1.0); text('5V G TX RX', 3.4, 34.0, .0+.8) if False else None
box(MX, MY, MX+22, MY+17); text('MP1584 set to 5V', MX+11, MY+8.5, 1.1)
text('BAT+', MX+6.0, MY+2.2, .8); text('BAT-', MX+6.0, MY+14.8, .8); text('5V', MX+16.6, MY+2.2, .8); text('GND', MX+16.0, MY+14.8, .8)
for ref, val, x, n in MR:
    text(val, x+2.54, 56.4, 1.0); text('+', x-.1, 57.5, .0+1.0) if False else None
    for k, t in enumerate(['BTS OUT','MOTOR 1','MOTOR 2']): text(t, x+2.54, 63.4+6.4*k, .8)
for k, t in enumerate(['BAT+','GND','SERVO+','GND']): text(t, 28.6+6.0*k, 79.2, .8)
text('ARM BUCK', 37.6, 87.0, 1.0)
for c in range(4): text(f'S{c+1}', 10.2+3.4*c, 80.0, .8)
for w, t in enumerate(['SIG','V+','GND']): text(t, 7.2 if w < 1 else 8.0, 82.0+2.54*w, .8)
text('SERVOS', 15.3, 78.4, 1.0)
text('RGB', 3.4, 47.0, 1.0); text('5V G TX RX', 3.9, 33.6, .8); text('R', 5.4, 38.0, .8); text('-', 5.4, 40.3, .8); text('G', 5.4, 42.6, .8); text('B', 5.4, 44.9, .8)
text('XT60  3S ONLY', 21.3, 3.0, .9, pcbnew.B_SilkS)
text('PATHFINDERS', 21, 48, 1.5, pcbnew.B_SilkS, th=.25); text('racebot carrier v4.3', 21, 51, 1.0, pcbnew.B_SilkS)

for f in b.GetFootprints():
    if f.GetReference() == 'J10':
        for p in f.Pads():
            if p.GetNetname() == 'VSERVO': p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    if f.GetReference() == 'J5':
        for p in f.Pads():
            if p.GetNumber() == '2': p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    if f.GetReference() == 'J9':
        for p in f.Pads(): p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    if f.GetReference() == 'U1R':
        for p in f.Pads():
            if p.GetNumber() == '2': p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
def trk(n, layer, w, *pts):
    for a, z in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*z)); t.SetWidth(FromMM(w)); t.SetLayer(layer); t.SetNet(net(n)); t.SetLocked(True); b.Add(t)
def via(x, y, n):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetWidth(FromMM(.9)); v.SetDrill(FromMM(.4)); v.SetNet(net(n)); v.SetLocked(True); b.Add(v)
# ELRS ground link, and fat stitched links for the TVS and input capacitor
for q in [(23,40),(23,46),(14.5,28),(20,26),(28,30),(40.5,41.5),(43,41.5),(17,77.6),(31.5,58.5),(26,62),(12,79),(24.5,57),(51.5,87.5)]: via(*q, 'GND')
for x in (56.0,57.4,58.8):
    for y in (77.9,79.1): via(x, y, '+BATT')
# ---- zones ----
def zone(n, layer, pts, prio=0, solid=True, name=''):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net(n)); z.SetAssignedPriority(prio); z.SetZoneName(name)
    o = z.Outline(); o.NewOutline()
    for x, y in pts: o.Append(FromMM(OX+x), FromMM(OY+y))
    z.SetLocalClearance(FromMM(.3)); z.SetMinThickness(FromMM(.3))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(FromMM(.35)); z.SetThermalReliefSpokeWidth(FromMM(.8))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z); return z
E = .5
if '--nozone' not in sys.argv:
    zone('BAT_IN', F_Cu, [(44.8,E),(51.4,E),(51.4,7.6),(59.5,7.6),(59.5,15.2),(52.6,15.2),(51.6,14.6),(44.8,14.6)], 4, True, 'BAT_IN')
    zone('+BATT', F_Cu, [(45.0,15.6),(59.5,15.6),(59.5,44.6),(45.6,44.6),(45.6,34.5),(44.9,34.5)], 3, True, 'BATT_SWITCHED')
    zone('+BATT', F_Cu, [(54.6,40),(59.5,40),(59.5,79.9),(55.2,79.9),(55.2,45),(54.6,45)], 3, True, 'BATT_TO_ARM')
    zone('+BATT', B_Cu, [(25.9,77.6),(59.5,77.6),(59.5,81.6),(52.6,81.6),(52.6,79.6),(31.2,79.6),(31.2,85.2),(25.9,85.2)], 6, True, 'BATT_TO_ARM_B')
    zone('GND', B_Cu, [(36.4,7.6),(59.5,7.6),(59.5,44),(36.4,44)], 3, True, 'GND_POWER')
    zone('VSERVO', F_Cu, [(8.6,83.3),(38.2,83.3),(38.2,80.0),(43.2,80.0),(43.2,88.8),(22.6,88.8),(22.6,85.8),(8.6,85.8)], 6, False, 'VSERVO')
    for ref, val, x, n in MR:
        for lay in (F_Cu, B_Cu):
            for q, sg in enumerate('+-'):
                xx = x+5.08*q; zone(n+sg, lay, [(xx-2.3,57.9),(xx+2.3,57.9),(xx+2.3,75.3),(xx-2.3,75.3)], 5, True, f'{n}{sg}')
    zone('GND', B_Cu, [(E,E),(W-E,E),(W-E,H-E),(E,H-E)], 0, False, 'GND_BOTTOM')
    zone('GND', F_Cu, [(E,E),(W-E,E),(W-E,H-E),(E,H-E)], 0, False, 'GND_TOP')
b.BuildConnectivity()
pcbnew.SaveBoard('racebot_carrier.kicad_pcb', b)
if '--dsn' in sys.argv: print('dsn', pcbnew.ExportSpecctraDSN(b, 'r.dsn'))
