import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
from collections import defaultdict
lengths=defaultdict(float); segs=defaultdict(list)
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and ('USB' in tr.GetNetname() or 'D_P' in tr.GetNetname() or 'D_N' in tr.GetNetname()):
        l=math.hypot(tr.GetEnd().x-tr.GetStart().x,tr.GetEnd().y-tr.GetStart().y)/1e6
        lengths[tr.GetNetname()]+=l
        segs[tr.GetNetname()].append((round(tr.GetStart().x/1e6,1),round(tr.GetStart().y/1e6,1),round(tr.GetEnd().x/1e6,1),round(tr.GetEnd().y/1e6,1),tr.GetLayerName(),round(tr.GetWidth()/1e6,2)))
for n,l in sorted(lengths.items()): print(n,round(l,2))
for n in lengths:
    if 'USBD' in n or 'USB_D' in n or n.endswith(('D_P','D_N')):
        print('---',n); [print(s) for s in segs[n]]
