import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for fp in b.GetFootprints():
    r=fp.GetReference()
    if r.startswith('C'):
        p=fp.GetPosition(); nets=[(pad.GetNumber(),pad.GetNetname()) for pad in fp.Pads()]
        print(r,round(p.x/1e6,1),round(p.y/1e6,1),nets)
