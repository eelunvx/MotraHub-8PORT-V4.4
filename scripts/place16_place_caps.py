import pcbnew
IN='/work/audit/_base16.kicad_pcb'
OUT='/work/_try16.kicad_pcb'
b=pcbnew.LoadBoard(IN)
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def mmpt(p): return (round(p.x/1e6,3),round(p.y/1e6,3))
def close(a,c,tol=0.004): return abs(a[0]-c[0])<=tol and abs(a[1]-c[1])<=tol
def same_pair(s,e,a,c):
    return (close(s,a) and close(e,c)) or (close(s,c) and close(e,a))
def modify(net,a,c,na,nc):
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA' or t.GetNetname()!=net: continue
        if same_pair(mmpt(t.GetStart()),mmpt(t.GetEnd()),tuple(a),tuple(c)):
            t.SetStart(V(*na)); t.SetEnd(V(*nc)); return
    raise RuntimeError(f'track not found {net} {a}->{c}')
def add_track(net,a,c,w=0.25):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(pcbnew.F_Cu); t.SetNet(b.FindNet(net)); b.Add(t)
def move_via(net,old,new):
    for t in b.GetTracks():
        if t.GetClass()!='PCB_VIA' or t.GetNetname()!=net: continue
        if close(mmpt(t.GetPosition()),tuple(old)):
            t.SetPosition(V(*new)); return
    raise RuntimeError(f'via not found {net} {old}')
# C108 (70.36,58.5) rot180: 3V3 right, GND left
modify('3V3',(70.85,58.5),(72.325,58.5),(70.84,58.5),(72.325,58.5))
modify('GND',(70.21,58.5),(69.3,58.3),(69.88,58.5),(69.3,58.3))
# C109 (70.5,59.68) rot0: 3V3 left, GND right
modify('3V3',(70.21,59.8),(70.21,60.5),(69.88,59.68),(70.21,60.5))
modify('GND',(70.85,59.8),(71.075,60.5),(70.84,59.68),(71.075,60.5))
# C110 (75.35,71.65) rot270: 3V3 top, GND bottom, GND via moved to (74.2,73.0)
modify('3V3',(75.8,71.35),(75.0,70.925),(75.35,71.17),(75.0,70.925))
modify('GND',(75.8,71.99),(75.01,71.85),(75.35,72.13),(74.45,73.02))
move_via('GND',(75.01,71.85),(74.45,73.02))
# EXT_ADC detour
modify('EXT_ADC',(73.2,74.7),(75.2,72.55),(73.2,74.7),(74.8,73.6))
modify('EXT_ADC',(75.2,72.55),(76.3,72.55),(74.8,73.6),(75.9,72.9))
modify('EXT_ADC',(76.3,72.55),(76.8,71.1),(75.9,72.9),(76.8,71.1))
# C111 (86.3,71.64) rot270
modify('3V3',(86.0,69.675),(86.0,71.15),(86.0,69.675),(86.3,71.16))
modify('3V3',(86.0,71.15),(86.8,71.15),(86.3,71.16),(86.883,71.607))
modify('3V3',(86.8,71.15),(86.8,72.5),(86.883,71.607),(87.467,72.053))
modify('3V3',(86.8,72.5),(88.05,72.5),(87.467,72.053),(88.05,72.5))
modify('GND',(86.0,71.79),(84.7,71.79),(85.6,71.75),(84.7,71.79))
add_track('GND',(86.3,72.12),(85.6,71.75))
lib='/work/lib/CTRL-8PORT.pretty'
caps=[('C108',70.36,58.35,180),('C109',70.36,59.68,0),('C110',75.35,71.65,270),('C111',86.3,71.64,270)]
for ref,cx,cy,rot in caps:
    fp=pcbnew.FootprintLoad(lib,'C_0402_1005Metric')
    fp.SetReference(ref); fp.SetValue('100nF/25V'); fp.SetFPID(pcbnew.LIB_ID('CTRL-8PORT','C_0402_1005Metric'))
    fp.SetPosition(V(cx,cy)); fp.SetOrientationDegrees(rot)
    for p in fp.Pads():
        if p.GetNumber()=='1': p.SetNet(b.FindNet('3V3'))
        elif p.GetNumber()=='2': p.SetNet(b.FindNet('GND'))
    fp.Reference().SetLayer(pcbnew.F_Fab); fp.Reference().SetVisible(False)
    b.Add(fp)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
pcbnew.SaveBoard(OUT,b); print('saved',OUT)
