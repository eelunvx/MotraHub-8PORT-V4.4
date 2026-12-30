import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for netname,pts,own in [('GND',[(69.2,58.5),(69.0,58.5),(70.2,56.5),(68.5,58.0)],('C108','1')),('3V3',[(72.9,69.9)],('C110','2'))]:
    net=b.FindNet(netname)
    print('===',netname)
    for x,y in pts:
        print('point',x,y)
        # list all pads/vias/tracks within thresholds using raw
        for fp in b.GetFootprints():
            for pad in fp.Pads():
                if not (pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.B_Cu)): continue
                if (fp.GetReference(),pad.GetNumber())==own: continue
                bb=pad.GetBoundingBox(); r=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
                dx=max(r[0]-x,0,x-r[2]); dy=max(r[1]-y,0,y-r[3]); d=math.hypot(dx,dy)
                lim=0.32 if pad.GetNetname()==netname else 0.5
                if d<lim: print('  PAD',fp.GetReference(),pad.GetNumber(),pad.GetNetname(),round(d,2))
        for t in b.GetTracks():
            if t.GetClass()=='PCB_VIA':
                if t.GetNetname()==netname: continue
                p=t.GetPosition(); vx,vy=p.x/1e6,p.y/1e6
                if math.hypot(vx-x,vy-y)<0.8: print('  VIA',t.GetNetname(),round(vx,2),round(vy,2),round(math.hypot(vx-x,vy-y),2))
