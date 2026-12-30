"""İki adın ortak öneki bir, iki veya üç kod noktasından oluşur."""
from os.path import commonprefix
from pathlib import Path
from string import Template

deneyler = []
for a, b in [('çilek', 'çiçek'), ('güneş', 'günlük'), ('çağla', 'çiçek')]:
    girdi = 'echo ' + a[0] + ' son'
    sol = 'echo ' + commonprefix([a, b])
    hedef = sol + ' son'
    deneyler.append(f'    sonuc=dene("{a}","{b}","{girdi}","{hedef}",{len(sol)},{len(hedef)});')
    deneyler.append('    eğer sonuc!=0 { ver sonuc; }')

sablon = Path(__file__).with_name('ortak_test.kem.in').read_text(encoding='utf-8')
print(Template(sablon).substitute(deneyler='\n'.join(deneyler)), end='')
