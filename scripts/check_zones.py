import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for z in b.Zones():
    bb=z.GetBoundingBox(); print(z.GetNetname(),z.GetLayerName(),'bbox',tuple(round(v/1e6,1) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())),'filled',z.IsFilled(),'area',round(z.GetFilledArea()/1e12,1))
