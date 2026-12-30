import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def seg_rect(p1,p2,r,cl):
    x1,y1=p1; x2,y2=p2
    if max(x1,x2)+cl<r[0] or min(x1,x2)-cl>r[2] or max(y1,y2)+cl<r[1] or min(y1,y2)-cl>r[3]: return False
    for i in range(41):
        t=i/40; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        if r[0]-cl<=x<=r[2]+cl and r[1]-cl<=y<=r[3]+cl: return True
    return False
def pt_seg(p,s1,s2):
    px,py=p; x1,y1=s1; x2,y2=s2; dx=x2-x1; dy=y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def seg_seg(a,b,c,d):
    best=min(pt_seg(a,c,d),pt_seg(b,c,d),pt_seg(c,a,b),pt_seg(d,a,b))
    for i in range(1,10):
        t=i/10; p=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); best=min(best,pt_seg(p,c,d))
        p=(c[0]+(d[0]-c[0])*t,c[1]+(d[1]-c[1])*t); best=min(best,pt_seg(p,a,b))
    return best
def diag(p1,p2,net,w=0.25,cl=0.16,ignore=()):
    print('=== seg',p1,p2,'net',net,'ignore',ignore)
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if (fp.GetReference(),pad.GetNumber()) in ignore: continue
            if pad.GetNetname()==net: continue
            bb=pad.GetBoundingBox(); r=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
            if seg_rect(p1,p2,r,w/2+cl): print(' PAD',fp.GetReference(),pad.GetNumber(),pad.GetNetname(),tuple(round(v,2) for v in r))
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':
            if t.GetNetname()==net: continue
            p=t.GetPosition(); x,y=p.x/1e6,p.y/1e6
            d=pt_seg((x,y),p1,p2)
            if d<0.3+w/2+0.2 and not (math.hypot(x-p1[0],y-p1[1])<0.4 or math.hypot(x-p2[0],y-p2[1])<0.4): print(' VIA',t.GetNetname(),round(d,3),round(x,2),round(y,2))
        else:
            if t.GetLayer()!=pcbnew.F_Cu or t.GetNetname()==net: continue
            s=t.GetStart(); e=t.GetEnd(); a=(s.x/1e6,s.y/1e6); c=(e.x/1e6,e.y/1e6)
            d=seg_seg(p1,p2,a,c)
            if d<w/2+t.GetWidth()/1e6/2+cl: print(' TRACK',t.GetNetname(),round(d,3),tuple(round(v,2) for v in a),tuple(round(v,2) for v in c),t.GetWidth()/1e6)
diag((29.77,37.02),(30.69,37.025),'3V3',ignore=(('C100','2'),('U2','14')))
diag((71.44,57.7),(70.59,58.01),'GND',ignore=(('C108','1'),))
diag((72.4,57.7),(73.7,57.7),'3V3',ignore=(('C108','2'),))
