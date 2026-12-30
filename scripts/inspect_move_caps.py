import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for ref in ['C37','C40','C44','C45']:
    fp=b.FindFootprintByReference(ref); p=fp.GetPosition(); print('==',ref,'center',p.x/1e6,p.y/1e6)
    for pad in fp.Pads():
        q=pad.GetPosition(); print(' pad',pad.GetNumber(),pad.GetNetname(),q.x/1e6,q.y/1e6)
        for t in b.GetTracks():
            if t.GetClass()=='PCB_TRACK':
                for ep in (t.GetStart(),t.GetEnd()):
                    if math.hypot(ep.x-q.x,ep.y-q.y)<400000:
                        print('  tr',t.GetNetname(),t.GetLayerName(),round(t.GetStart().x/1e6,2),round(t.GetStart().y/1e6,2),'->',round(t.GetEnd().x/1e6,2),round(t.GetEnd().y/1e6,2),'w',t.GetWidth()/1e6)
            elif t.GetClass()=='PCB_VIA':
                if math.hypot(t.GetPosition().x-q.x,t.GetPosition().y-q.y)<400000:
                    print('  via',t.GetNetname(),round(t.GetPosition().x/1e6,2),round(t.GetPosition().y/1e6,2))
    # also tracks touching other endpoint of pad stub tracks
for ref in ['C37','C40','C44','C45']:
    fp=b.FindFootprintByReference(ref)
    ends=set()
    for pad in fp.Pads():
        q=pad.GetPosition()
        for t in b.GetTracks():
            if t.GetClass()=='PCB_TRACK':
                for a,bb in [(t.GetStart(),t.GetEnd()),(t.GetEnd(),t.GetStart())]:
                    if math.hypot(a.x-q.x,a.y-q.y)<400000:
                        # far end if track long >.5mm
                        if math.hypot(bb.x-q.x,bb.y-q.y)>450000:
                            ends.add((t.GetNetname(),bb.x,bb.y))
    print('-- far endpoints',ref)
    for net,ex,ey in ends:
        print(' endpoint',net,round(ex/1e6,2),round(ey/1e6,2))
        # show tracks/vias at that endpoint
        for t in b.GetTracks():
            if t.GetClass()=='PCB_TRACK':
                for ep in (t.GetStart(),t.GetEnd()):
                    if math.hypot(ep.x-ex,ep.y-ey)<300000 and t.GetNetname()==net:
                        print('   touches tr',t.GetLayerName(),round(t.GetStart().x/1e6,2),round(t.GetStart().y/1e6,2),'->',round(t.GetEnd().x/1e6,2),round(t.GetEnd().y/1e6,2))
            elif t.GetClass()=='PCB_VIA' and t.GetNetname()==net:
                if math.hypot(t.GetPosition().x-ex,t.GetPosition().y-ey)<300000:
                    print('   touches via',round(t.GetPosition().x/1e6,2),round(t.GetPosition().y/1e6,2))
