#!/usr/bin/env python3
from pathlib import Path
p = Path('MotraHub-8PORT-V4.4.kicad_pcb')
s = p.read_text(encoding='utf-8')
shift = 7.12
for name, oldx in [('P4',48),('P5',80),('P6',112),('P7',144)]:
    newx = oldx - shift
    old = f'\t(gr_text "{name}"\n\t\t(at {oldx} 123 0)\n'
    new = f'\t(gr_text "{name}"\n\t\t(at {newx:.2f} 123 0)\n'
    assert s.count(old) == 1, (name, s.count(old))
    s = s.replace(old, new)
p.write_text(s, encoding='utf-8')
print('shifted P4-P7 by', shift, 'mm; new x=40.88/72.88/104.88/136.88')
