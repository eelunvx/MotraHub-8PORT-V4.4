import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
src=open('/work/scripts/place15_add_caps_pcb.py').read()
exec(src.split("# 1) reroute")[0].replace("b=pcbnew.LoadBoard(BOARD)","# loaded"))
fp=b.FindFootprintByReference('U1'); pad=next(p for p in fp.Pads() if p.GetNumber()=='10')
pxy=(pad.GetPosition().x/1e6,pad.GetPosition().y/1e6)
net=b.FindNet('GND')
# temporarily ignore old via/track? just scan via spots not colliding with old; later remove old
found=[]
for ir in range(5,51):
    r=ir*0.1
    for ang in range(0,360,10):
        x=round(pxy[0]+r*math.cos(math.radians(ang)),2); y=round(pxy[1]+r*math.sin(math.radians(ang)),2)
        if not via_clear(x,y,net,('U1','10')): continue
        if not seg_clear(pxy,(x,y),net,0.25,[('U1','10')]): continue
        found.append((round(r,2),x,y,ang))
    if found: break
print('pin10',pxy,'nearest GND via candidates',found[:10])
