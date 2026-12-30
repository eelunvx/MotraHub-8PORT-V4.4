import pcbnew, math, collections
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read(); ns={'b':b}
exec(src.split("# 1) reroute")[0].replace("b=pcbnew.LoadBoard(BOARD)","# loaded"),ns)
via_clear=ns['via_clear']; net3=b.FindNet('3V3'); netg=b.FindNet('GND')
vias=[(t.GetNetname(),t.GetPosition().x/1e6,t.GetPosition().y/1e6) for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
# transition endpoint pools per port: endpoints of B.Cu P* tracks that lie within 0.15mm of any via (same net)
T=collections.defaultdict(list)
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA' or t.GetLayer()!=pcbnew.B_Cu: continue
    nm=t.GetNetname()
    if not (nm.startswith('P') and ('_TX_' in nm or '_RX_' in nm)): continue
    port=nm.split('_')[0]
    for p in (t.GetStart(),t.GetEnd()):
        x,y=p.x/1e6,p.y/1e6
        if any(n==nm and math.hypot(x-vx,y-vy)<0.2 for n,vx,vy in vias): T[port].append((round(x,2),round(y,2),nm))
def find_pair(tx,ty):
    best=[]
    for ir in range(4,26):
        r=ir*0.1
        for ang in range(0,360,15):
            x=round(tx+r*math.cos(math.radians(ang)),2); y=round(ty+r*math.sin(math.radians(ang)),2)
            if not via_clear(x,y,net3): continue
            for rr in [0.9,1.0,1.1,1.2]:
                for aa in range(0,360,20):
                    gx=round(x+rr*math.cos(math.radians(aa)),2); gy=round(y+rr*math.sin(math.radians(aa)),2)
                    if via_clear(gx,gy,netg):
                        # avoid existing GND via duplicate too close (handled by via_clear same net d<0.6)
                        best.append((round(math.hypot(x-tx,y-ty),2),x,y,gx,gy))
            if best: break
        if best: break
    return sorted(best)[:1]
for port in sorted(T):
    pts=T[port]; xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    # pick transition endpoints nearest the median y, excluding extremes
    sy=sorted(ys); med=sy[len(sy)//2]
    cands=sorted(pts,key=lambda p:abs(p[1]-med))[:6]
    print(port,'transitions',len(pts),'y range',round(min(ys),1),round(max(ys),1),'med',round(med,1),'try',cands[:3])
    found=None
    for x,y,nm in cands:
        fp=find_pair(x,y)
        if fp: found=(x,y,nm,fp[0]); break
    print('  RESULT',found)
