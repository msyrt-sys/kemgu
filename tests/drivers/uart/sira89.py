"""QMP, konuğun yayımladığı ham z sırasını bağımsız olay modeli ile karşılaştırır."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import struct
import subprocess
import sys

from ag_arm_derle import derle
from arm_ramfb_kahin import kabuk_ac
from arm_kabuk_parite import ISTEM
from dalga43_arm import EK, tus, bellek
from bekle import bekle
from masa_ozet import arm_hazir


def olcum(w, derleyici):
    kaynak = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    # Var olan profil tablosunu yalnız bu ölçüm imajında 36 sözcük uzat.
    for eski, yeni in (
        ('ARF_MASA_PROFIL: mantıksal=yanlış', 'ARF_MASA_PROFIL: mantıksal=doğru'),
        ('arf_masa_profili=malloc(48)', 'arf_masa_profili=malloc(336)'),
        ('kg_yaz64(p+24,sunum-bas);', '''kg_yaz64(p+48,taban);
                kg_yaz64(p+56,m.odak olarak tam64);
                kg_yaz64(p+64,kem_bump);
                değişken adet: tam64=0;
                için pencere: m.pencereler {
                    eğer pencere.acik ve değil pencere.kucuk ve pencere.masa_no==m.masa_no {
                        kg_yaz64(p+80+adet*8,pencere.kimlik olarak tam64);
                        adet=adet+1;
                    }
                }
                kg_yaz64(p+72,adet);
                kg_yaz64(p+24,sunum-bas);''')):
        assert kaynak.count(eski) == 1, eski
        kaynak = kaynak.replace(eski, yeni)
    yol = w/'olcum.kem'
    yol.write_text(kaynak, encoding='utf-8')
    return derle(w, derleyici, yol)


def kos(w, imaj, n):
    nm = subprocess.check_output(['llvm-nm', imaj.with_suffix('.elf')], text=True)
    simge = {s.split()[-1]: int(s.split()[0], 16) for s in nm.splitlines() if len(s.split()) == 3}
    with kabuk_ac(w/'vm', imaj, True, dosyalar={'ayarlar': {'sistem.cfg': b'ekran=1024x768\n'}},
                  ek=EK) as (c, q, _):
        c.yaz(b'baslat masaustu oturum\n')
        hazir = arm_hazir(c)[0]
        assert hazir == b'MASAUSTU HAZIR 1024x768', hazir
        p, = struct.unpack('<Q', bellek(w, q, simge['arf_masa_profili'], 8))
        assert p

        def oku():
            return struct.unpack('<42Q', bellek(w, q, p, 336))

        ilk = oku()
        sira = [1, 2]
        kare = ilk[0]
        rast = Random(89)
        say = {}
        taban = ilk[6]
        assert taban and ilk[7] == 2 and ilk[9:12] == (2, 1, 2)
        for i in range(n):
            ad = 'ac' if i < 30 else rast.choice(['gec', 'kapat', 'ac', 'tasi', 'boyut'])
            if ad == 'ac' and len(sira) == 32:
                ad = 'kapat'
            if ad in ('gec', 'kapat') and len(sira) < 2:
                ad = 'ac'
            if ad == 'ac':
                sira.append(next(j for j in range(1, 33) if j not in sira))
                tus(q, 'n', 'ctrl')
            elif ad == 'kapat':
                sira.pop()
                tus(q, 'f4', 'alt')
            elif ad == 'gec':
                sira.append(sira.pop(-2))
                tus(q, 'tab', 'alt')
            else:
                tus(q, rast.choice(['right', 'left', 'down', 'up']), 'alt',
                    *(['shift'] if ad == 'boyut' else []))
            v = bekle(f'Kare {i}', oku, lambda t: t[0] > kare, aralik=.002, surec=c.surec)
            assert v[0] == kare+1 and v[6] == taban and v[7] == sira[-1], (i, ad, v, sira)
            assert v[9] == len(sira) and list(v[10:10+v[9]]) == sira, (i, ad, v, sira)
            # Tek RAMFB tahsisi. Canlı blok başlığının boyu da aynı kalmalı.
            blok, = struct.unpack('<Q', bellek(w, q, taban-16, 8))
            assert 1024*768*4+16 <= blok <= 1920*1080*4+64 and taban+blok-16 <= v[8]
            kare = v[0]
            say[ad] = say.get(ad, 0)+1
        c.yaz(b'q')
        c.bekle(ISTEM)
        print('H6 tohum 89 adım', n, say, 'RAMFB', blok, 'heap farkı', v[8]-ilk[8], flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='s89-') as tmp:
        w = Path(tmp).resolve()
        kos(w, olcum(w, sys.argv[1]), int(sys.argv[2]))
