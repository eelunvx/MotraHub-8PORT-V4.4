import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read()
# execute only definitions before reroute section
exec(src.split("# 1) reroute")[0].replace("b=pcbnew.LoadBoard(BOARD)","# loaded"))
for ref,pnum,netname in [('C108','1','GND'),('C108','2','3V3'),('C109','2','3V3'),('C110','2','3V3')]:
    fp=b.FindFootprintByReference(ref); pad=next(p for p in fp.Pads() if p.GetNumber()==pnum)
    pxy=(pad.GetPosition().x/1e6,pad.GetPosition().y/1e6); bb=pad.GetBoundingBox(); prect=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
    net=b.FindNet(netname); found=[]
    for ir in range(5,41):
        r=ir*0.1
        for ang in range(0,360,10):
            x=round(pxy[0]+r*math.cos(math.radians(ang)),2); y=round(pxy[1]+r*math.sin(math.radians(ang)),2)
            if rect_dist(prect,x,y)<0.3+0.2: continue
            if not via_clear(x,y,net,(ref,pnum)): continue
            path=try_path(pxy,(x,y),net,[(ref,pnum)])
            if path: found.append((round(r,2),x,y,ang,len(path)))
        if found: break
    print(ref,netname,pxy,'first r',found[:4])
