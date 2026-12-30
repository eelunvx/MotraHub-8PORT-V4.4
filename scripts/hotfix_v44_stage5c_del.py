import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def mm(v): return round(v/1e6,4)
def same(a,b,tol=0.003): return abs(a[0]-b[0])<tol and abs(a[1]-b[1])<tol
ALL=list(b.GetTracks()); rem=0
for t in ALL:
    nm=t.GetNetname()
    if nm=='RESET_BTN':
        b.Remove(t); rem+=1; continue
    if nm=='BOOT0' and not isinstance(t,pcbnew.PCB_VIA) and t.GetLayer()==pcbnew.F_Cu:
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        for seg in [((76.8,55.7),(76.8,57.6)),((76.8,57.6),(76.0,58.4)),((76.0,58.4),(75.0,58.4))]:
            if (same(a,seg[0]) and same(c,seg[1])) or (same(a,seg[1]) and same(c,seg[0])):
                b.Remove(t); rem+=1; break
print('removed',rem)
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb')
