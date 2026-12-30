import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
fp0=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty','C_0201_0603Metric')
def rect_dist(r,x,y):
    dx=max(r[0]-x,0,x-r[2]); dy=max(r[1]-y,0,y-r[3]); return math.hypot(dx,dy)
def pt_seg(p,s1,s2):
    px,py=p; x1,y1=s1; x2,y2=s2; dx=x2-x1; dy=y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
pads=[];vias=[];segs=[]
for fp in b.GetFootprints():
    for pad in fp.Pads():
        bb=pad.GetBoundingBox(); pads.append((fp.GetReference(),pad.GetNumber(),pad.GetNetname(),(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); vias.append((t.GetNetname(),p.x/1e6,p.y/1e6))
    else:
        s=t.GetStart();e=t.GetEnd();segs.append((t.GetNetname(),t.GetLayerName(),(s.x/1e6,s.y/1e6),(e.x/1e6,e.y/1e6),t.GetWidth()/1e6))
def vclear(x,y,net,ownref):
    if not (1<=x<=159 and 1<=y<=129): return False
    rad=0.3
    for ref,num,pnet,r in pads:
        if ref==ownref: continue
        if rect_dist(r,x,y)<rad+0.2: return False
    for vnet,vx,vy in vias:
        if vnet==net: continue
        if math.hypot(vx-x,vy-y)<0.8: return False
    for snet,layer,p1,p2,w in segs:
        if snet==net: continue
        if pt_seg((x,y),p1,p2)<rad+w/2+0.2: return False
    return True
for label,cx,cy,rot,ref in [('pin6',70.53,58.5,0,'C108'),('pin11',70.53,59.8,0,'C109'),('pin50',86.0,71.47,90,'C111'),('pin28',75.8,71.67,90,'C110')]:
    fp=pcbnew.FOOTPRINT(fp0); fp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); fp.SetOrientationDegrees(rot)
    print('===',label,cx,cy,rot)
    for p in fp.Pads():
        bb=p.GetBoundingBox(); r=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
        xy=(p.GetPosition().x/1e6,p.GetPosition().y/1e6)
        print('  pad',p.GetNumber(),tuple(round(v,2) for v in xy),'rect',tuple(round(v,2) for v in r))
        # search vclear ignoring own pads for both nets
        for net in ['3V3','GND']:
            best=None
            for ir in range(5,26):
                rr=ir*0.1
                for ang in range(0,360,10):
                    x=round(xy[0]+rr*math.cos(math.radians(ang)),2); y=round(xy[1]+rr*math.sin(math.radians(ang)),2)
                    if rect_dist(r,x,y)<0.3+0.18: continue
                    if vclear(x,y,net,ref): best=(round(rr,2),x,y,ang); break
                if best: break
            print('   ',net,'nearest via spot',best)
