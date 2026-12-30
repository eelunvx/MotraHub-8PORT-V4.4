import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
ALL=list(b.GetTracks())
n=0
for t in ALL:
    if t.GetNetname()!='RESET_BTN': continue
    if isinstance(t,pcbnew.PCB_VIA):
        x=t.GetPosition().x/1e6; y=t.GetPosition().y/1e6
        if x<40: b.Remove(t); n+=1
    else:
        x=t.GetStart().x/1e6; y=t.GetStart().y/1e6
        if x<40: b.Remove(t); n+=1
print('removed',n)
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb')
