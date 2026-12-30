import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def mm(v): return round(v/1e6,4)
ALL=list(b.GetTracks())
n=b.FindNet('RESET_BTN'); done=False
for t in ALL:
    if isinstance(t,pcbnew.PCB_VIA) or t.GetNetname()!='RESET_BTN' or t.GetLayer()!=pcbnew.F_Cu: continue
    a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
    if {a,c}=={(75.0,54.325),(75.3,56.5)}:
        b.Remove(t); done=True
print('removed reset track',done)
for t in ALL:
    if isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='U3_RX':
        p=(mm(t.GetPosition().x),mm(t.GetPosition().y))
        if abs(p[0]-79.5)<0.01 and abs(p[1]-55.7)<0.01:
            b.Remove(t); print('removed u3rx via',p)
    if not isinstance(t,pcbnew.PCB_VIA) and t.GetNetname()=='LED13' and t.GetLayer()==pcbnew.F_Cu:
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if {a,c}=={(109.525,90.135),(107.8,90.135)}:
            b.Remove(t); print('removed led stub',a,c)
for (x1,y1,x2,y2) in [(75.0,54.325,75.0,56.2),(75.0,56.2,75.3,56.5)]:
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(0.2)); t.SetLayer(pcbnew.F_Cu); t.SetNet(n); b.Add(t)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb')
