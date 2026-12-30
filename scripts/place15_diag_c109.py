import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def pt_seg(p,s1,s2):
    px,py=p; x1,y1=s1; x2,y2=s2; dx=x2-x1; dy=y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def seg_rect(p1,p2,r,cl):
    for i in range(41):
        t=i/40; x=p1[0]+(p2[0]-p1[0])*t; y=p1[1]+(p2[1]-p1[1])*t
        if r[0]-cl<=x<=r[2]+cl and r[1]-cl<=y<=r[3]+cl: return True
    return False
def seg_seg(a,b,c,d):
    best=min(pt_seg(a,c,d),pt_seg(b,c,d),pt_seg(c,a,b),pt_seg(d,a,b))
    for i in range(1,10):
        t=i/10; best=min(best,pt_seg((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t),c,d))
        best=min(best,pt_seg((c[0]+(d[0]-c[0])*t,c[1]+(d[1]-c[1])*t),a,b))
    return best
pts=[(70.85,59.8),(70.85,58.5)]
w=0.25; ignore=[('C109','2'),('C108','2')]
for p1,p2 in zip(pts,pts[1:]):
    print('SEG',p1,p2)
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if not (pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.B_Cu)): continue
            if (fp.GetReference(),pad.GetNumber()) in ignore or pad.GetNetname()=='3V3': continue
            bb=pad.GetBoundingBox(); r=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
            if seg_rect(p1,p2,r,w/2+0.16): print(' PAD',fp.GetReference(),pad.GetNumber(),pad.GetNetname(),tuple(round(v,2) for v in r))
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':
            if t.GetNetname()=='3V3': continue
            p=t.GetPosition(); x,y=p.x/1e6,p.y/1e6
            if pt_seg((x,y),p1,p2)<0.3+w/2+0.2: print(' VIA',t.GetNetname(),round(x,2),round(y,2),round(pt_seg((x,y),p1,p2),2))
        elif t.GetLayer()==pcbnew.F_Cu and t.GetNetname()!='3V3':
            s=t.GetStart();e=t.GetEnd(); a=(s.x/1e6,s.y/1e6); c=(e.x/1e6,e.y/1e6)
            d=seg_seg(p1,p2,a,c)
            if d<w/2+t.GetWidth()/1e6/2+0.16: print(' TRK',t.GetNetname(),round(d,3),a,c)
