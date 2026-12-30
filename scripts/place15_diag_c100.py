import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
p1=(29.77,37.02); p2=(30.69,37.025); w=0.25; cl=0.16
def seg_rect(p1,p2,r,cl):
    x1,y1=p1; x2,y2=p2
    for i in range(41):
        t=i/40; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        if r[0]-cl<=x<=r[2]+cl and r[1]-cl<=y<=r[3]+cl: return True
    return False
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if (fp.GetReference(),pad.GetNumber()) in [('C100','2'),('U2','14')]: continue
        bb=pad.GetBoundingBox(); r=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
        if seg_rect(p1,p2,r,w/2+cl): print('PAD HIT',fp.GetReference(),pad.GetNumber(),pad.GetNetname(),tuple(round(v,2) for v in r))
for t in b.GetTracks():
    if t.GetLayer()!=pcbnew.F_Cu or t.GetClass()=='PCB_VIA': continue
    if t.GetNetname()=='3V3': continue
    s=t.GetStart(); e=t.GetEnd(); a=(s.x/1e6,s.y/1e6); c=(e.x/1e6,e.y/1e6)
    # approximate collision by bbox around segment
    if min(a[0],c[0])-1<30.2 and max(a[0],c[0])+1>29.3 and min(a[1],c[1])-1<37.6 and max(a[1],c[1])+1>36.5:
        print('TRACK NEAR',t.GetNetname(),round(t.GetWidth()/1e6,2),tuple(round(v,2) for v in a),tuple(round(v,2) for v in c))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA' and t.GetNetname()!='3V3':
        p=t.GetPosition(); x,y=p.x/1e6,p.y/1e6
        if 28.5<x<31.5 and 35.5<y<38.5: print('VIA NEAR',t.GetNetname(),round(x,2),round(y,2))
