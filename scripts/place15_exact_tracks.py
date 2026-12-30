import pcbnew
b=pcbnew.LoadBoard('/work/audit/tmp_clean.kicad_pcb')
for net in ['EXT_ADC']:
    for t in b.GetTracks():
        if t.GetClass()!='PCB_VIA' and t.GetNetname()==net and t.GetLayer()==pcbnew.F_Cu:
            s=t.GetStart();e=t.GetEnd();
            print(net,t.GetWidth()/1e6,s.x/1e6,s.y/1e6,e.x/1e6,e.y/1e6)
for t in b.GetTracks():
    if t.GetClass()!='PCB_VIA' and t.GetNetname()=='3V3' and t.GetLayer()==pcbnew.F_Cu:
        s=t.GetStart();e=t.GetEnd()
        if abs(s.x/1e6-86)<0.1 or abs(e.x/1e6-86)<0.1:
            print('3V3',t.GetWidth()/1e6,s.x/1e6,s.y/1e6,e.x/1e6,e.y/1e6)
