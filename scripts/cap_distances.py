import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
u=b.FindFootprintByReference('U1')
vdd=[(p.GetNumber(),p.GetPosition().x/1e6,p.GetPosition().y/1e6) for p in u.Pads() if p.GetNetname()=='3V3']
gnd=[(p.GetNumber(),p.GetPosition().x/1e6,p.GetPosition().y/1e6) for p in u.Pads() if p.GetNetname()=='GND']
for ref in ['C36','C37','C38','C39','C40','C41','C42','C43','C44','C45']:
    fp=b.FindFootprintByReference(ref); best=None
    for pad in fp.Pads():
        if pad.GetNetname()!='3V3': continue
        q=pad.GetPosition(); x,y=q.x/1e6,q.y/1e6
        for pn,vx,vy in vdd:
            d=math.hypot(x-vx,y-vy)
            if best is None or d<best[0]: best=(d,pn,pad.GetNumber(),round(x,2),round(y,2))
    print(ref,'nearest 3V3 pad to U1 3V3 pin:',tuple(round(z,2) if isinstance(z,float) else z for z in best))
