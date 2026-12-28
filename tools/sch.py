"""Writes racebot_carrier.kicad_sch from the same netlist the PCB uses."""
import pcbnew, uuid
b=pcbnew.LoadBoard('racebot_carrier.kicad_pcb'); U=lambda:str(uuid.uuid4()); root=U()
right=['VIN','GND','D13 BTS_EN','D12','D14','D27','D26','D25','D33','D32','D35','D34','VN','VP','EN']
left=['3V3','GND','D15','D2','D4','RX2','TX2','D5','D18','D19','D21','RX0','TX0','D22','D23']
names={'U3':['1OE','1A0','2Y0','1A1','2Y1','1A2','2Y2','1A3','2Y3','GND','2A3','1Y3','2A2','1Y2','2A1','1Y1','2A0','1Y0','2OE','VCC'],'J1':['BAT-','BAT+'],'SW1':['FROM BATTERY','TO BOT'],'J5':['5V','GND','ELRS TX','ELRS RX'],'D1':['RED','CATHODE','GREEN','BLUE'],'U2':['IN+','IN-','OUT+','OUT-'],'J9':['BUCK IN+','BUCK IN-','BUCK OUT+','BUCK OUT-'],'J10':[f'S{c} {t}' for c in (1,2,3,4) for t in ('SIG','V+','GND')]}
for k in (1,2,3,4): names[f'Q{k}']=['GND','IN','INH','OUT','SR','IS','VS','OUT TAB']; names[f'J{10+k}']=['MOTOR 1','MOTOR 2']
pos={'J1':(38,45),'SW1':(38,66),'C1':(38,87),'U2':(38,112),'J9':(38,140),'C2':(38,165),'C3':(38,186),'C4':(38,204),'U1':(100,75),'J5':(100,125),'D1':(100,150),'R1':(100,175),'R2':(100,190),'R3':(100,205),'R8':(100,220),'J10':(170,235),'U3':(100,262),'C5':(38,222),'R19':(38,238),'R20':(38,250),'R21':(38,262),'R22':(38,274),'R23':(38,286)}
for k in (1,2,3,4):
    y=52+44*(k-1); pos[f'Q{k}']=(215,y); pos[f'R{3+k}']=(170,y-10); pos[f'R{10+k}']=(265,y-12); pos[f'R{14+k}']=(265,y+6); pos[f'C{10+k}']=(320,y-12); pos[f'J{10+k}']=(320,y+8)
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
    elif r=='U3': L=[p for p in pins if int(p[0])<11]; Rr=[p for p in pins if int(p[0])>10][::-1]
    elif r[0]=='Q': L=[p for p in pins if p[0] in '123']; Rr=[p for p in pins if p[0] in '45678']
    elif len(pins)==2 and r not in ('J1','J11','J12','J13','J14'): L=pins[:1]; Rr=pins[1:]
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
notes=[(20,20,'PATHFINDERS racebot v5.3: four BTS7960B half bridges on the board, 74HC244 buffer, ESP32, ELRS, 4 arm servos',2.0),(200,232,'BTS7960B wired as in the Infineon datasheet and the IBT-2 module: ESP32 to 74HC244 to 10k into IN, 10k SR to GND, 10k IS to GND, 470nF VS to GND at each chip.',1.5),(200,238,'INH of all four comes from ESP32 D13 through the 74HC244 and 1k. Low resets a chip that has shut down hot. Fuse goes in the battery + lead.',1.5),(200,244,'74HC244 runs on 3.3V, so ESP32 signals read cleanly. 30k pull downs keep the motors off while the ESP32 starts. Set the MP1584 to 5.0V before fitting.',1.5)]
for x,y,t,z in notes: inst.append(f'(text "{t}" (at {q(x,y)} 0) (effects (font (size {z} {z})) (justify left bottom)) (uuid {U()}))')
open('racebot_carrier.kicad_sch','w').write(f'(kicad_sch (version 20230121) (generator eeschema) (uuid {root}) (paper "User" 420 310) (lib_symbols {" ".join(lib)}) {" ".join(inst)} (sheet_instances (path "/" (page "1"))))')
