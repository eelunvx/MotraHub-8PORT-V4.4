import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def mm(v): return round(v/1e6,4)
for t in list(b.GetTracks()):
    if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='U3_RX' or t.GetLayer()!=pcbnew.B_Cu: continue
    a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
    if {a,c}=={(75.4,59.8),(79.5,55.7)}:
        b.Remove(t); print('removed old diag',a,c)
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb')
