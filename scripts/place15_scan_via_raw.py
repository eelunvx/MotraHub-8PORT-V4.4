import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read()
exec(src.split("# 1) reroute")[0].replace("b=pcbnew.LoadBoard(BOARD)","# loaded"))
fp=b.FindFootprintByReference('C109'); pad=next(p for p in fp.Pads() if p.GetNumber()=='2')
pxy=(pad.GetPosition().x/1e6,pad.GetPosition().y/1e6); net=b.FindNet('3V3')
res=[]
for ir in range(4,31):
    r=ir*0.1
    for ang in range(0,360,15):
        x=round(pxy[0]+r*math.cos(math.radians(ang)),2); y=round(pxy[1]+r*math.sin(math.radians(ang)),2)
        if via_clear(x,y,net,('C109','2')): res.append((round(r,2),x,y,ang))
print('raw via_clear',len(res),res[:20])
