import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def rect_dist(r,x,y):
    dx=max(r[0]-x,0,x-r[2]); dy=max(r[1]-y,0,y-r[3]); return math.hypot(dx,dy)
def pt_seg(p,s1,s2):
    px,py=p; x1,y1=s1; x2,y2=s2; dx=x2-x1; dy=y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
x,y=70.21,57.6; net='GND'
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if not (pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.B_Cu)): continue
        bb=pad.GetBoundingBox(); r=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
        d=rect_dist(r,x,y)
        if d<0.51: print('PAD',fp.GetReference(),pad.GetNumber(),pad.GetNetname(),round(d,3),tuple(round(v,2) for v in r))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); vx,vy=p.x/1e6,p.y/1e6
        if math.hypot(vx-x,vy-y)<0.81: print('VIA',t.GetNetname(),round(vx,2),round(vy,2),round(math.hypot(vx-x,vy-y),3))
    else:
        s=t.GetStart();e=t.GetEnd(); a=(s.x/1e6,s.y/1e6); c=(e.x/1e6,e.y/1e6); w=t.GetWidth()/1e6
        d=pt_seg((x,y),a,c)
        if d<0.3+w/2+0.21: print('TRK',t.GetLayerName(),t.GetNetname(),round(d,3),a,c,round(w,2))
