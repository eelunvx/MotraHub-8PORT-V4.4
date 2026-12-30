import pcbnew, math
PCB='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(PCB)
old=(138.4,73.9); new=(138.85,73.70)
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and tr.GetNetname()=='EXT_HGATE':
        for attr in ('Start','End'):
            p=getattr(tr,'Get'+attr)().x/1e6,getattr(tr,'Get'+attr)().y/1e6
            if math.hypot(p[0]-old[0],p[1]-old[1])<0.15:
                if attr=='Start': tr.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(new[0]),pcbnew.FromMM(new[1])))
                else: tr.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(new[0]),pcbnew.FromMM(new[1])))
                print('relink',tr.GetLayerName(),attr)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); pcbnew.SaveBoard(PCB,b)
