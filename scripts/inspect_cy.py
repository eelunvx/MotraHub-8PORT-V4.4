import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for ref in ['U2','C100','U6','C104']:
    fp=b.FindFootprintByReference(ref)
    cy=fp.GetCourtyard(pcbnew.F_CrtYd); bb=cy.BBox() if cy.OutlineCount() else None
    print(ref,'pos',tuple(round(v/1e6,2) for v in (fp.GetPosition().x,fp.GetPosition().y)),'rot',fp.GetOrientationDegrees(),'crtyd',None if not bb else tuple(round(v/1e6,2) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())))
    if ref=='U2':
        for p in fp.Pads():
            if p.GetNumber()=='14': print(' U2 pin14',round(p.GetPosition().x/1e6,2),round(p.GetPosition().y/1e6,2))
