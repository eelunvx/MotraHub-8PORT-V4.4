import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb'); u=b.FindFootprintByReference('U1')
for p in u.Pads():
    n=p.GetNumber()
    if n in [str(i) for i in range(4,13)]:
        bb=p.GetBoundingBox(); print(n,p.GetNetname(),round(p.GetPosition().x/1e6,3),round(p.GetPosition().y/1e6,3),tuple(round(v/1e6,3) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())))
