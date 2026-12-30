import pcbnew, collections
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for nm in ['P0_TX_P','P0_TX_N','P0_RX_P','P0_RX_N']:
    pts=set(); segs=[]
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA' or t.GetLayer()!=pcbnew.B_Cu or t.GetNetname()!=nm: continue
        s=t.GetStart(); e=t.GetEnd(); a=(round(s.x/1e6,2),round(s.y/1e6,2)); c=(round(e.x/1e6,2),round(e.y/1e6,2)); pts|={a,c}; segs.append((a,c))
    print(nm, sorted(pts,key=lambda p:p[1]))
