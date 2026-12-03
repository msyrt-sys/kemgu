"""Depodaki PSF1 Unicode tablosundan erken GOP için ASCII bitmapini çıkar."""
from pathlib import Path
import re
import struct
import sys

kaynak, hedef = map(Path,sys.argv[1:])
b=bytes.fromhex(''.join(re.findall(r'font_parca\(b,\s*"([0-9a-f]+)"\)',kaynak.read_text())))
assert b[:4]==bytes([54,4,3,16])
i=4+512*16
glif={}
for indeks in range(512):
    while True:
        kod,=struct.unpack_from('<H',b,i);i+=2
        if kod==0xffff:break
        if 32<=kod<127:glif[kod]=b[4+16*indeks:20+16*indeks]
assert len(glif)==95
hedef.write_text('static const unsigned char font[95][16]={\n'+''.join(
    ' {'+','.join(f'0x{x:02x}' for x in glif[k])+'},\n' for k in range(32,127))+'};\n')
