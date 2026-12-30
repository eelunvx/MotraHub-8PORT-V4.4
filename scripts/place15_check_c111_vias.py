import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for net,xy in [('3V3',(75.8,54.25)),('GND',(75.8,55.21))]:
    best=[]
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA' and t.GetNetname()==net:
            p=t.GetPosition(); d=math.hypot(p.x/1e6-xy[0],p.y/1e6-xy[1]); best.append((round(d,2),p.x/1e6,p.y/1e6))
    best.sort(); print(net,best[:6])
