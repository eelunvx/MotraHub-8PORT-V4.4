import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def mm(v): return round(v/1e6,4)
for t in list(b.GetTracks()):
    if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='NRST': continue
    a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
    if t.GetLayer()==pcbnew.F_Cu and ((abs(a[0]-72.325)<.01 and abs(a[1]-62.5)<.01) or (abs(c[0]-72.325)<.01 and abs(c[1]-62.5)<.01)):
        b.Remove(t); print('removed stub',a,c)
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb')
