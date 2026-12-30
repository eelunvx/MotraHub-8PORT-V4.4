import pcbnew
PCB='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(PCB)
nets=set()
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and tr.GetNetname().startswith('P') and ('_TX_' in tr.GetNetname() or '_RX_' in tr.GetNetname()):
        nets.add(tr.GetNetname())
print('nets',len(nets))
n=0
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and tr.GetNetname() in nets:
        if abs(tr.GetWidth()/1e6-0.13)<0.005:
            tr.SetWidth(pcbnew.FromMM(0.15)); n+=1
print('widened',n)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); pcbnew.SaveBoard(PCB,b)
