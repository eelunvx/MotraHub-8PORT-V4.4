import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
new=pcbnew.VECTOR2I(pcbnew.FromMM(84.7), pcbnew.FromMM(71.79))
old=pcbnew.VECTOR2I(pcbnew.FromMM(85.1), pcbnew.FromMM(71.9))
dv=dt=0
for t in list(b.GetTracks()):
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition()
        if t.GetNetname()=='GND' and abs(p.x-old.x)<1000 and abs(p.y-old.y)<1000:
            t.SetPosition(new); dv+=1
    else:
        if t.GetNetname()!='GND': continue
        s=t.GetStart(); e=t.GetEnd()
        if abs(s.x-pcbnew.FromMM(86.0))<1000 and abs(s.y-pcbnew.FromMM(71.79))<1000 and abs(e.x-old.x)<1000 and abs(e.y-old.y)<1000:
            t.SetEnd(new); dt+=1
pcbnew.SaveBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb', b)
print('reverted via',dv,'track',dt)
