import pcbnew
b=pcbnew.LoadBoard('/work/audit/V44_place07_smooth.kicad_pcb')
for z in b.Zones():
    print('layer_id',z.GetLayer(),b.GetLayerName(z.GetLayer()),z.GetNetname(),'area_mm2',round(z.GetFilledArea()/1e12,1))
