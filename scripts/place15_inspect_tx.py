import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for ref in ['U2','U6']:
    u=b.FindFootprintByReference(ref); print(ref,'orient',u.GetOrientationDegrees(),'pos',u.GetPosition().x/1e6,u.GetPosition().y/1e6)
    for p in u.Pads():
        if p.GetNetname()=='3V3': print(' ',p.GetNumber(),round(p.GetPosition().x/1e6,3),round(p.GetPosition().y/1e6,3))
for ref in ['U3','U4','U5','U7','U8','U9']:
    u=b.FindFootprintByReference(ref)
    print(ref,'orient',u.GetOrientationDegrees(),'3V3',[(p.GetNumber(),round(p.GetPosition().x/1e6,2),round(p.GetPosition().y/1e6,2)) for p in u.Pads() if p.GetNetname()=='3V3'])
