import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
u=b.FindFootprintByReference('U1')
for p in u.Pads():
    if p.GetNetname()=='3V3':
        print(p.GetNumber(),round(p.GetPosition().x/1e6,2),round(p.GetPosition().y/1e6,2))
