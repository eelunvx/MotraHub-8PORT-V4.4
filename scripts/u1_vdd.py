import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb'); u=b.FindFootprintByReference('U1')
for p in u.Pads():
    if p.GetNetname() in ('3V3','GND'):
        bb=p.GetBoundingBox(); x=p.GetPosition().x/1e6;y=p.GetPosition().y/1e6
        if p.GetNetname()=='3V3': print('VDD',p.GetNumber(),round(x,2),round(y,2),tuple(round(v/1e6,2) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())))
