import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def rect_dist(r,x,y):
    dx=max(r[0]-x,0,x-r[2]); dy=max(r[1]-y,0,y-r[3]); return math.hypot(dx,dy)
def pt_seg(p,s1,s2):
    px,py=p; x1,y1=s1; x2,y2=s2; dx=x2-x1; dy=y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def reason(x,y,netname='3V3',own=('C108','2')):
    out=[]
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if not (pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.B_Cu)): continue
            if (fp.GetReference(),pad.GetNumber())==own: continue
            bb=pad.GetBoundingBox(); r=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
            d=rect_dist(r,x,y); lim=0.32 if pad.GetNetname()==netname else 0.5
            if d<lim: out.append(('PAD',fp.GetReference(),pad.GetNumber(),pad.GetNetname(),round(d,2)))
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':
            if t.GetNetname()==netname: 
                p=t.GetPosition();
                if math.hypot(p.x/1e6-x,p.y/1e6-y)<0.6: out.append(('VIA',t.GetNetname(),round(p.x/1e6,2),round(p.y/1e6,2)))
            else:
                p=t.GetPosition(); d=math.hypot(p.x/1e6-x,p.y/1e6-y)
                if d<0.8: out.append(('VIA',t.GetNetname(),round(p.x/1e6,2),round(p.y/1e6,2),round(d,2)))
        else:
            if t.GetNetname()==netname: continue
            s=t.GetStart();e=t.GetEnd(); a=(s.x/1e6,s.y/1e6); c=(e.x/1e6,e.y/1e6);w=t.GetWidth()/1e6
            d=pt_seg((x,y),a,c)
            if d<0.3+w/2+0.2: out.append(('TRK',t.GetLayerName(),t.GetNetname(),round(d,2),tuple(round(v,2) for v in a),tuple(round(v,2) for v in c)))
    return out
for pt in [(70.85,57.6),(70.5,57.5),(71.3,57.2),(70.3,56.9),(72.0,56.5),(70.85,60.9),(69.6,60.4),(72.4,60.5)]:
    print(pt, reason(*pt)[:6])
