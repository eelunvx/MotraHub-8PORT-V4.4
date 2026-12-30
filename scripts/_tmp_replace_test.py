import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
lib='/work/lib/CTRL-8PORT.pretty'
for fp in list(b.GetFootprints()):
    ref=fp.GetReference()
    if ref not in ('C108','C109','C110','C111'): continue
    pos=fp.GetPosition(); rot=fp.GetOrientationDegrees()
    try: path=fp.GetPath()
    except Exception as e: path=None
    nf=pcbnew.FootprintLoad(lib,'C_0402_1005Metric')
    nf.SetReference(ref); nf.SetValue(fp.GetValue())
    nf.SetPosition(pos); nf.SetOrientationDegrees(rot)
    nf.SetFPID(pcbnew.LIB_ID('CTRL-8PORT','C_0402_1005Metric'))
    if path is not None:
        try: nf.SetPath(path)
        except Exception as e: print('setpath err',ref,e)
    b.Add(nf); b.Remove(fp)
    print('replaced',ref,pos.x/1e6,pos.y/1e6,rot)
pcbnew.SaveBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb',b)
