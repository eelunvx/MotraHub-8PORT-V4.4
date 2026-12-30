import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for ref in ['C108','C109','C110','C111','C100']:
    fp=b.FindFootprintByReference(ref)
    print(ref,'rot',fp.GetOrientationDegrees(),[(p.GetNumber(),p.GetNetname(),round(p.GetPosition().x/1e6,2),round(p.GetPosition().y/1e6,2)) for p in fp.Pads() if p.GetNumber() in ('1','2')])
