import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
u=b.FindFootprintByReference('U1')
for p in u.Pads():
    x,y=p.GetPosition().x/1e6,p.GetPosition().y/1e6
    if x>86 and y<60:
        print('U1 pad',p.GetNumber(),p.GetNetname(),round(x,2),round(y,2))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); x,y=p.x/1e6,p.y/1e6
        if x>86 and y<58 and x<93:
            print('VIA',t.GetNetname(),round(x,2),round(y,2))
