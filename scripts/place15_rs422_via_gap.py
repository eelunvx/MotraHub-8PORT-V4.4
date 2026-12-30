import pcbnew, math, collections
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
v3=[(t.GetPosition().x/1e6,t.GetPosition().y/1e6) for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='3V3']
vg=[(t.GetPosition().x/1e6,t.GetPosition().y/1e6) for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND']
# track endpoints that have a via (layer transition) near; list all B.Cu P* endpoints
pts=collections.defaultdict(set)
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA' or t.GetLayer()!=pcbnew.B_Cu: continue
    nm=t.GetNetname()
    if not (nm.startswith('P') and ('_TX_' in nm or '_RX_' in nm)): continue
    s=t.GetStart(); e=t.GetEnd(); pts[nm].add((round(s.x/1e6,2),round(s.y/1e6,2))); pts[nm].add((round(e.x/1e6,2),round(e.y/1e6,2)))
for nm in sorted(pts):
    P=sorted(pts[nm]); worst=[]
    for x,y in P:
        d3=min(math.hypot(x-a,y-b) for a,b in v3); dg=min(math.hypot(x-a,y-b) for a,b in vg)
        worst.append((round(max(d3,dg),2),round(d3,2),round(dg,2),x,y))
    worst.sort(reverse=True)
    print(nm,'endpoints',len(P),'worst3',worst[:2])
