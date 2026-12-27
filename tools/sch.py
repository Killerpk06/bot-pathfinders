"""Writes racebot_carrier.kicad_sch from the same netlist the PCB uses."""
import pcbnew, uuid
b=pcbnew.LoadBoard('racebot_carrier.kicad_pcb'); U=lambda:str(uuid.uuid4()); root=U()
right=['VIN','GND','D13','D12','D14','D27','D26','D25','D33','D32','D35','D34','VN','VP','EN']
left=['3V3','GND','D15','D2','D4','RX2','TX2','D5','D18','D19','D21','RX0','TX0','D22','D23']
names={'J1':['BAT-','BAT+'],'SW1':['FROM BATTERY','TO BOT'],'J2':['RIGHT B-','RIGHT B+','LEFT B-','LEFT B+'],'J3':['VCC','GND','R_EN+L_EN','RPWM','LPWM'],'J4':['VCC','GND','R_EN+L_EN','RPWM','LPWM'],'J5':['5V','GND','ELRS TX','ELRS RX'],'D1':['RED','CATHODE','GREEN','BLUE'],'U2':['IN+','IN-','OUT+','OUT-'],'J7':['BTS M+','BTS M-','MOTOR1 +','MOTOR1 -','MOTOR2 +','MOTOR2 -'],'J8':['BTS M+','BTS M-','MOTOR1 +','MOTOR1 -','MOTOR2 +','MOTOR2 -'],'J9':['BUCK IN+','BUCK IN-','BUCK OUT+','BUCK OUT-'],'J10':['S1 SIG', 'S1 V+', 'S1 GND', 'S2 SIG', 'S2 V+', 'S2 GND', 'S3 SIG', 'S3 V+', 'S3 GND', 'S4 SIG', 'S4 V+', 'S4 GND']}
pos={'J1':(40,45),'SW1':(40,75),'C1':(40,100),'J2':(40,130),'U2':(100,45),'J9':(100,75),'C2':(100,100),'C3':(40,155),'C4':(40,172),'R1':(100,125),'R2':(100,145),'R3':(100,165),'U1':(165,80),'J7':(165,130),'J8':(165,155),'J3':(222,45),'J4':(222,70),'J5':(222,95),'D1':(222,120),'J10':(262,60)}
lib=[];inst=[];paths=[]
g=lambda v:round(round(v/1.27)*1.27,2)
def q(x,y): return f'{x:.2f} {y:.2f}'
for f in b.GetFootprints():
    r=f.GetReference()
    if r not in pos: continue
    pins=[]; seen=set()
    for p in f.Pads():
        n=p.GetNumber()
        if n and n not in seen: seen.add(n); pins.append((n,p.GetNetname()))
    if r=='U1': L=[p for p in pins if int(p[0])<16]; Rr=[p for p in pins if int(p[0])>15]
    elif len(pins)==2 and r!='J1': L=pins[:1]; Rr=pins[1:]
    else: L=[]; Rr=pins
    def nm(n):
        if r=='U1': return left[int(n)-1] if int(n)<16 else right[30-int(n)]
        return names[r][int(n)-1] if r in names else '~'
    h=max(len(L),len(Rr)); w=12.7 if r=='U1' else (7.62 if r in names else 2.54); top=(h-1)*2.54/2
    top=g(top); s=f'racebot:{r}'
    body=f'(symbol "{r}_0_1" (rectangle (start {-w} {top+2.54}) (end {w} {g(top-(h-1)*2.54)-2.54}) (stroke (width 0.254) (type default)) (fill (type background))))'
    ps='';X,Y=g(pos[r][0]),g(pos[r][1])
    for side,lst in ((-1,L),(1,Rr)):
        for i,(n,netn) in enumerate(lst):
            y=top-2.54*i; x=side*(w+2.54)
            ps+=f'(pin passive line (at {x:.2f} {y:.2f} {0 if side<0 else 180}) (length 2.54) (name "{nm(n)}" (effects (font (size 1.0 1.0)))) (number "{n}" (effects (font (size 1.0 1.0)))))'
            px,py=X+x,Y-y
            if not netn or netn.startswith('NC_'): inst.append(f'(no_connect (at {q(px,py)}) (uuid {U()}))')
            else: inst.append(f'(global_label "{netn}" (shape bidirectional) (at {q(px,py)} {180 if side<0 else 0}) (effects (font (size 1.27 1.27)) (justify {"right" if side<0 else "left"})) (uuid {U()}))')
    pr=lambda k,v,yy,hide='':f'(property "{k}" "{v}" (at 0 {yy:.2f} 0) (effects (font (size 1.27 1.27)){hide}))'
    lib.append(f'(symbol "{s}" (pin_names (offset 0.5)) (in_bom yes) (on_board yes) {pr("Reference",r[0],0)} {pr("Value",f.GetValue(),0)} {pr("Footprint","",0," hide")} {pr("Datasheet","",0," hide")} {body} (symbol "{r}_1_1" {ps}))')
    u=U(); fid=f.GetFPIDAsString()
    P=lambda k,v,x,y,hide='':f'(property "{k}" "{v}" (at {q(x,y)} 0) (effects (font (size 1.27 1.27)){hide}))'
    inst.append(f'(symbol (lib_id "{s}") (at {q(X,Y)} 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {u}) {P("Reference",r,X,Y-top-6.35)} {P("Value",f.GetValue(),X,Y-top-4)} {P("Footprint",fid,X,Y," hide")} {P("Datasheet","",X,Y," hide")} (instances (project "racebot_carrier" (path "/{root}" (reference "{r}") (unit 1)))))')
notes=[(20,22,'PATHFINDERS racebot carrier v4.4: 2x BTS7960 modules, ESP32, ELRS, 4 arm servos',2.0),(20,186,'BTS: tie R_EN and L_EN to EN. Leave R_IS and L_IS open. Set MP1584 to 5V before fitting.',1.4),(20,191,'Fuse goes in the battery + lead, not on this board.',1.5)]
for x,y,t,z in notes: inst.append(f'(text "{t}" (at {q(x,y)} 0) (effects (font (size {z} {z})) (justify left bottom)) (uuid {U()}))')
open('racebot_carrier.kicad_sch','w').write(f'(kicad_sch (version 20230121) (generator eeschema) (uuid {root}) (paper "A4") (lib_symbols {" ".join(lib)}) {" ".join(inst)} (sheet_instances (path "/" (page "1"))))')
