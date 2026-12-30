import uuid,re,pathlib
base=pathlib.Path('.')
def add_caps(fn, refs, y=800.1, footprint='CTRL-8PORT:C_0603_1608Metric', value='100nF/25V'):
    s=(base/fn).read_text()
    # get sheet instance path template from existing symbol reference refs anchor
    m=re.search(r'\(instances \(project "MotraHub-8PORT-V4.4" \(path "([^"]+)" \(reference "C\d+"\)', s)
    assert m, 'no instance path'
    path=m.group(1)
    blocks=[]
    for i,ref in enumerate(refs):
        cx=101.6+25.4*i; cy=y
        u=lambda tag: str(uuid.uuid5(uuid.NAMESPACE_URL, f'place15/{fn}/{ref}/{tag}'))
        blocks.append(f'''\t(symbol
\t\t(lib_id "CTRL:PASSIVE2") (at {cx:.2f} {cy:.2f} 0) (unit 1)
\t\t(exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
\t\t(uuid "{u('sym')}")
\t\t(property "Reference" "{ref}" (at {cx:.2f} {cy-4.06:.2f} 0) (effects (font (size 1.27 1.27))))
\t\t(property "Value" "{value}" (at {cx:.2f} {cy+4.06:.2f} 0) (effects (font (size 1.27 1.27))))
\t\t(property "Footprint" "{footprint}" (at {cx:.2f} {cy:.2f} 0) (hide yes) (effects (font (size 1.0 1.0))))
\t\t(property "Datasheet" "" (at {cx:.2f} {cy:.2f} 0) (hide yes) (effects (font (size 1.0 1.0))))
\t\t(pin "1" (uuid "{u('p1')}"))
\t\t(pin "2" (uuid "{u('p2')}"))
\t\t(instances (project "MotraHub-8PORT-V4.4" (path "{path}" (reference "{ref}") (unit 1))))
\t)
\t(global_label "3V3" (shape passive) (at {cx-8.89:.2f} {cy:.2f} 0) (fields_autoplaced yes)
\t\t(effects (font (size 1.0 1.0)) (justify right)) (uuid "{u('l3v3')}")
\t\t(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {cx-8.89:.2f} {cy:.2f} 0) (effects (font (size 1.27 1.27)) (justify right) (hide yes)))
\t)
\t(global_label "GND" (shape passive) (at {cx+8.89:.2f} {cy:.2f} 0) (fields_autoplaced yes)
\t\t(effects (font (size 1.0 1.0)) (justify left)) (uuid "{u('lgnd')}")
\t\t(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {cx+8.89:.2f} {cy:.2f} 0) (effects (font (size 1.27 1.27)) (justify left) (hide yes)))
\t)
''')
    needle='\t(embedded_fonts no)\n)'
    assert needle in s, 'tail not found '+fn
    s=s.replace(needle, ''.join(blocks)+needle, 1)
    (base/fn).write_text(s)
    print('added', len(refs), 'to', fn, refs)
add_caps('PORT_CH1_8.kicad_sch', [f'C{100+i}' for i in range(8)], y=800.1, footprint='CTRL-8PORT:C_0402_1005Metric')
add_caps('MCU_CH32V307.kicad_sch', [f'C{108+i}' for i in range(4)], y=800.1, footprint='CTRL-8PORT:C_0201_0603Metric')
