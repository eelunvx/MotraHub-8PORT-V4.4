import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for fp in list(b.GetFootprints()):
    if fp.GetReference() in ('C108','C109','C110','C111'):
        b.Remove(fp)
pcbnew.SaveBoard('/work/audit/_base16.kicad_pcb',b)
print('saved base16')
