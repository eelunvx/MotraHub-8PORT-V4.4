import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
# copy funcs from script
exec(open('/work/scripts/place15_add_caps_pcb.py').read().split("# 1) reroute")[0].replace("b=pcbnew.LoadBoard(BOARD)","# loaded already"))
fp=b.FindFootprintByReference('C108'); pad=next(p for p in fp.Pads() if p.GetNetname()=='GND')
pxy=(pad.GetPosition().x/1e6,pad.GetPosition().y/1e6); bb=pad.GetBoundingBox(); prect=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
print('pad',pxy,'rect',prect,'num',pad.GetNumber(),'net',pad.GetNetname())
net=netg; ref='C108'; padnum=pad.GetNumber()
for ir in range(7,13):
    r=ir*0.1; cnt={'rd':0,'vc':0,'path':0,'ok':0}
    for ang in range(0,360,10):
        x=round(pxy[0]+r*math.cos(math.radians(ang)),2); y=round(pxy[1]+r*math.sin(math.radians(ang)),2)
        if rect_dist(prect,x,y)<0.3+0.2: cnt['rd']+=1; continue
        if not via_clear(x,y,net,(ref,padnum)): cnt['vc']+=1; continue
        if not try_path(pxy,(x,y),net,[(ref,padnum)]): cnt['path']+=1; continue
        cnt['ok']+=1
        if cnt['ok']<=2: print(' r',round(r,1),'OK',x,y,ang)
    print(' r',round(r,1),cnt)
