import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for fp in b.GetFootprints():
    if not fp.GetReference().startswith('C'): continue
    nets=[pad.GetNetname() for pad in fp.Pads()]
    if '3V3' in nets and 'GND' in nets:
        p=fp.GetPosition(); print(fp.GetReference(),'3V3-GND',round(p.x/1e6,1),round(p.y/1e6,1))
# U2 pads
for ref in ['U2']:
    fp=b.FindFootprintByReference(ref)
    for pad in fp.Pads():
        p=pad.GetPosition(); print(ref,pad.GetNumber(),pad.GetNetname(),round(p.x/1e6,2),round(p.y/1e6,2))
