import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
u=b.FindFootprintByReference('U1')
for p in u.Pads():
    x,y=p.GetPosition().x/1e6,p.GetPosition().y/1e6
    if y<54.0:
        print(p.GetNumber(),p.GetNetname(),round(x,2),round(y,2))
