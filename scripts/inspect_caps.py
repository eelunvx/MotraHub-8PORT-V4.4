import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for ref in ['C36','C37','C38','C39','C40','C41','C42','C43','C44','C45']:
    fp=b.FindFootprintByReference(ref)
    print('==',ref,'pos',fp.GetPosition().x/1e6,fp.GetPosition().y/1e6,'rot',fp.GetOrientationDegrees())
    for pad in fp.Pads():
        pos=pad.GetPosition(); print(' pad',pad.GetNumber(),pad.GetNetname(),round(pos.x/1e6,2),round(pos.y/1e6,2),'size',pad.GetSize().x/1e6,pad.GetSize().y/1e6)
        # tracks endpoints within .4mm
        for tr in b.GetTracks():
            if tr.GetClass()=='PCB_TRACK':
                for ep in [tr.GetStart(),tr.GetEnd()]:
                    if math.hypot(ep.x-pos.x,ep.y-pos.y)<400000:
                        print('   tr',tr.GetNetname(),tr.GetLayerName(),round(tr.GetStart().x/1e6,2),round(tr.GetStart().y/1e6,2),'->',round(tr.GetEnd().x/1e6,2),round(tr.GetEnd().y/1e6,2),'w',tr.GetWidth()/1e6)
            elif tr.GetClass()=='PCB_VIA':
                if math.hypot(tr.GetPosition().x-pos.x,tr.GetPosition().y-pos.y)<400000:
                    print('   via',tr.GetNetname(),round(tr.GetPosition().x/1e6,2),round(tr.GetPosition().y/1e6,2))
