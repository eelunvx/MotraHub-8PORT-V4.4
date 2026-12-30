import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
x0,x1,y0,y1=33.5,38.0,53.5,57.5
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK':
        sx,sy,ex,ey=tr.GetStart().x/1e6,tr.GetStart().y/1e6,tr.GetEnd().x/1e6,tr.GetEnd().y/1e6
        if not (max(sx,ex)<x0 or min(sx,ex)>x1 or max(sy,ey)<y0 or min(sy,ey)>y1):
            print('TR',tr.GetNetname(),tr.GetLayerName(),sx,sy,ex,ey,'w',tr.GetWidth()/1e6)
    elif tr.GetClass()=='PCB_VIA':
        p=tr.GetPosition(); x,y=p.x/1e6,p.y/1e6
        if x0<=x<=x1 and y0<=y<=y1: print('VIA',tr.GetNetname(),x,y)
for fp in b.GetFootprints():
    for pad in fp.Pads():
        bb=pad.GetBoundingBox(); l,t,r,bt=bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6
        if not (r<x0 or l>x1 or bt<y0 or t>y1): print('PAD',fp.GetReference(),pad.GetNumber(),pad.GetNetname(),round(l,1),round(t,1),round(r,1),round(bt,1))
