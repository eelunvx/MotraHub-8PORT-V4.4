import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
vias=[]
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA' and t.GetNetname()=='3V3':
        p=t.GetPosition(); vias.append((p.x/1e6,p.y/1e6))
for label,xy in [('C108 pad',(70.85,58.5)),('pin6',(72.325,58.5)),('C109 pad',(70.85,59.8)),('pin11',(72.325,61.0))]:
    ds=sorted((round(math.hypot(x-xy[0],y-xy[1]),2),x,y) for x,y in vias)
    print(label,xy,ds[:5])
