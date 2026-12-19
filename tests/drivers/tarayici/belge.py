"""Kılavuzdaki sayıları tek kaynaktaki bütçelerle karşılaştır."""
from pathlib import Path
import re

s = Path('test/kullanici/tarayici/sinir.kem').read_text(encoding='utf-8')
b = Path('belgeler/Tarayici_T1.md').read_text(encoding='utf-8')
kod = re.findall(r'genel sabit (\w+): tam32 = (\d+);', s)
belge = re.findall(r'^\| (\w+) \| (\d+) \|', b, re.M)
assert kod and kod == belge, (kod, belge)
print('T1 sınır tablosu OK', len(kod))

s = Path('test/kullanici/tarayici/butce.kem').read_text(encoding='utf-8')
b = Path('belgeler/Tarayici_T2.md').read_text(encoding='utf-8')
s, t3 = s.split('// T3.', 1)
kod = re.findall(r'genel sabit (\w+): tam32 = (\d+);', s)
belge = re.findall(r'^\| (\w+) \| (\d+) \|', b, re.M)
assert kod and kod == belge, (kod, belge)
print('T2 sınır tablosu OK', len(kod))

b = Path('belgeler/Tarayici_T3.md').read_text(encoding='utf-8')
kod = re.findall(r'genel sabit (\w+): tam32 = (\d+);', t3)
belge = re.findall(r'^\| (\w+) \| (\d+) \|', b, re.M)
assert kod and kod == belge, (kod, belge)
print('T3 sınır tablosu OK', len(kod))
