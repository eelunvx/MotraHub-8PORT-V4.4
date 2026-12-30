import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def mm(v): return round(v/1e6,4)
for t in list(b.GetTracks()):
    if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='LED13': continue
    a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
    if t.GetLayer()==pcbnew.F_Cu and ((abs(a[0]-109.525)<.01 and abs(a[1]-90.135)<.01) or (abs(c[0]-109.525)<.01 and abs(c[1]-90.135)<.01)) and max(abs(a[0]-107.8),abs(c[0]-107.8))<.01:
        b.Remove(t); print('removed',a,c)
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb')
