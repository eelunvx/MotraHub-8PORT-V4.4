import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetLayer()==pcbnew.F_SilkS:
        print(repr(d.GetText()),'pos',round(d.GetPosition().x/1e6,1),round(d.GetPosition().y/1e6,1),'size',d.GetTextWidth()/1e6,d.GetTextHeight()/1e6,'thick',d.GetTextThickness()/1e6)
