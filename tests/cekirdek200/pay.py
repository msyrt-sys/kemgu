"""Yalnız geçici imajda seri yoklamanın ve FD vekilinin süre payları."""
from pathlib import Path
from statistics import median
from unittest.mock import patch
from tempfile import TemporaryDirectory

import asama
from boz import degistir
from kapali import simge
from olc200 import MASA, arm_olc, denetle, elfler, kaynak, oku
from smp_kahin import sayac

# Dalga 197 bağlayıcısı yedi QMP simgesini dışa açar. Üretim ABI'si ve
# deneydeki PID dönüşü değişmez. Kullanılmayan ilk argüman pencereyi seçer.
def isaretle(s):
    s += '\n'+''.join(f'küresel değişken iz197_{i}: tam64=0;\n' for i in range(7))
    s = degistir(s, 'eğer num==11 ve (kmmu_esr_oku()>>26)==21 { kg_yaz64(sp,kg_oku64(r+64));',
                 'eğer num==11 ve (kmmu_esr_oku()>>26)==21 { iz197_0=kg_oku64(sp); kg_yaz64(sp,kg_oku64(r+64));')
    satir, = [l for l in s.splitlines() if 'değişken s: tam32=arm_seri_topla(kmmu_uart_taban(),ham!=' in l]
    s = degistir(s, satir, '    değişken ilk200: tam64=kgic_sayac();\n'+satir+'''
    güvensiz {
        değişken fark200: tam64=kgic_sayac()-ilk200;
        eğer iz197_0==1 { iz197_1=iz197_1+1; iz197_2=iz197_2+fark200; }
        eğer iz197_0==2 { iz197_4=iz197_4+1; iz197_5=iz197_5+fark200; }
    }''')
    return degistir(s, 'sonuc=afd_vekil(r);', '''değişken ilk200: tam64=kgic_sayac();
            sonuc=afd_vekil(r);
            değişken fark200: tam64=kgic_sayac()-ilk200;
            eğer iz197_0==1 { iz197_3=iz197_3+fark200; }
            eğer iz197_0==2 { iz197_6=iz197_6+fark200; }''')


def olc(w):
    with patch.object(asama, 'isaretle', isaretle):
        asama.derle(w, '')
    imaj = w/'kem_os.img'
    s = kaynak(True, oku(MASA))
    for i, ad in enumerate(('boru186', 'cift200'), 1):
        j = s.index('işlev '+ad+'(')
        k = s.index('bas=masa_profil_saat();', j)
        s = s[:k]+f'sis_cagir(11,{i},0,0); '+s[k:]
        k = s.index('bildir(', k)
        s = s[:k]+'sis_pid(); '+s[k:]
    elf = elfler(w, True, s)
    adres = [simge(imaj, f'iz197_{i}') for i in range(1, 7)]
    grup = []
    for i in range(7):
        d = w/str(i)
        pay = []
        def oku_pay(q, hz):
            pay.extend(sayac(q, d, a) for a in adres)
            assert hz == 1000000000
        v, _, _ = arm_olc(d, elf, 12, imaj, gozlem=oku_pay)
        denetle(v)
        assert pay[0] == pay[1] == pay[3] == pay[4] == 0 and min(pay[2],pay[5]) > 0
        assert pay[1]+pay[2] < v['boru'] and pay[4]+pay[5] < v['cift']
        grup.append([v['boru'], *pay[:3], v['cift'], *pay[3:]])
        print(grup[-1])
    print('Boru, çift. Sırayla toplam ns, yoklama sayısı, yoklama ns, FD ns')
    print([median(x) for x in zip(*grup, strict=True)])


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='pay200-') as td:
        olc(Path(td).resolve())
