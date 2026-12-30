import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for fp in b.GetFootprints():
    if fp.GetReference()=='U1':
        bb=fp.GetBoundingBox()
        print('U1 bbox mm',bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6, 'pos',fp.GetPosition().x/1e6,fp.GetPosition().y/1e6)
        for p in fp.Pads():
            if p.GetNumber() in ('1','11','50','51','100'):
                print('pad',p.GetNumber(),p.GetPosition().x/1e6,p.GetPosition().y/1e6)
