import pcbnew, math, collections
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read()
ns={'b':b}; exec(src.split("# 1) reroute")[0].replace("b=pcbnew.LoadBoard(BOARD)","# loaded"),ns)
via_clear=ns['via_clear']; rect_dist=ns['rect_dist']; net=b.FindNet('3V3')
# collect extreme endpoints per port (P0-P7), top min y, bottom max y; all endpoints that are near connector edge
E=collections.defaultdict(list)
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA' or t.GetLayer()!=pcbnew.B_Cu: continue
    nm=t.GetNetname()
    if not (nm.startswith('P') and ('_TX_' in nm or '_RX_' in nm)): continue
    port=nm.split('_')[0]
    for p in (t.GetStart(),t.GetEnd()): E[port].append((p.x/1e6,p.y/1e6,nm))
gnds=[(t.GetPosition().x/1e6,t.GetPosition().y/1e6) for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND']
for port in sorted(E):
    pts=E[port]; top=port in ('P0','P1','P2','P3')
    # connector-side cluster: top y<30 or bottom y>100
    edge=[p for p in pts if (p[1]<30 if top else p[1]>100)]
    xs=[p[0] for p in edge]; ys=[p[1] for p in edge]
    cx=round(sum(xs)/len(xs),2); cy=round(sum(ys)/len(ys),2)
    print(port,'edge pts',len(edge),'centroid',(cx,cy),'x',round(min(xs),1),round(max(xs),1),'y',round(min(ys),1),round(max(ys),1))
    # find existing GND via within3mm of centroid, then valid 3V3 via within1.1mm of it
    gc=sorted([(math.hypot(x-cx,y-cy),x,y) for x,y in gnds if math.hypot(x-cx,y-cy)<4])[:8]
    good=[]
    for dg,gx,gy in gc:
        for r in [0.8,0.9,1.0,1.1]:
            for ang in range(0,360,20):
                x=round(gx+r*math.cos(math.radians(ang)),2); y=round(gy+r*math.sin(math.radians(ang)),2)
                if via_clear(x,y,net): good.append((round(dg,2),round(math.hypot(x-cx,y-cy),2),x,y,gx,gy)); break
            if good: break
    good.sort(); print('  good pairs',good[:2])
