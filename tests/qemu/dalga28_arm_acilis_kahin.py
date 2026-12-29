"""ARM kabuğu için konuk sayaç profili ve konak ilk istem süresi."""
import argparse
from pathlib import Path
import re
from statistics import median

from ag_arm_derle import derle
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini

IZ = re.compile(rb'^ARM PROFIL (giris|disk|istem) ([0-9a-fA-F]+) ([0-9a-fA-F]+)\r?$', re.MULTILINE)


def izle(kaynak, hedef):
    s = kaynak.read_text(encoding='utf-8')
    tanim = '''işlev dalga28_arm_iz(ad: metin) {
    değişken zaman: tam64 = kgic_sayac();
    uart_metin("ARM PROFIL "); uart_metin(ad); uart_metin(" ");
    uart_onaltilik(zaman olarak dtam64); uart_metin(" ");
    uart_onaltilik(kz_cntfrq() olarak dtam64); uart_satir("");
}
'''
    yerler = (
        ('işlev main() -> tam32 {\n', 'giris'),
        ('                UART_D28_DISK\n', 'disk'),
        ('    uart_metin("kemgu> ");\n    iken doğru {', 'istem'),
    )
    disk = re.search(r'^ +eşleş av_bagla(?:_bolumler)?\([^\n]+\n', s, re.MULTILINE)
    assert disk is not None
    s = s[:disk.start()] + '                UART_D28_DISK\n' + s[disk.start():]
    for im, ad in yerler:
        assert s.count(im) == 1, (ad, s.count(im))
        c = f'    dalga28_arm_iz("{ad}");\n'
        if ad == 'giris':
            s = s.replace(im, tanim+im+c, 1)
        elif ad == 'disk':
            s = s.replace(im,c,1)
        else:
            s = s.replace(im,c+im,1)
    hedef.write_text(s, encoding='utf-8')


def tur(w, kaynak, derleyici, tekrar, *, erken=False):
    w.mkdir()
    izli = w/'profil.kem'
    izle(kaynak,izli)
    imaj = derle(w/'imaj',derleyici,izli)
    konak, konuk, disk = [], [], []
    for i in range(tekrar):
        with kabuk_ac(w/f'tur-{i}', imaj) as (c, q, sure):
            seri = c.seri.read_bytes()
            assert seri.count(ISTEM)==1 and q.call('query-status')['running']
            if erken:
                # Yavaş tanı yolu, hızlı bir konakta bile süreyle gizlenmesin.
                assert b'[2] HEAP DIZI OK' not in seri, 'Erken kabuk yerine tam tanı yolu'
            c.komut('echo acilis',b'acilis\n')
            iz = [(ad,int(t,16),int(f,16)) for ad,t,f in IZ.findall(seri)]
            assert [p[0] for p in iz]==[b'giris',b'disk',b'istem'], iz
            assert 0<iz[0][2]==iz[1][2]==iz[2][2] and iz[0][1]<iz[1][1]<iz[2][1],iz
            konak.append(sure)
            konuk.append((iz[2][1]-iz[0][1])*1000/iz[0][2])
            disk.append((iz[2][1]-iz[1][1])*1000/iz[0][2])
    print(f'ARM ACILIS {derleyici.name} {w.name}: konak={median(konak):.2f} ms '
          f'konuk={median(konuk):.2f} ms diskten-isteme={median(disk):.2f} ms '
          f'konuk örnekleri={[round(x,2) for x in konuk]}', flush=True)
    return median(konuk)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tekrar',type=int,default=5)
    p.add_argument('--kaynak',type=Path,default=Path('build/kem_os_comb.kem'))
    p.add_argument('--once',type=Path)
    p.add_argument('--azami-konuk-ms',type=float)
    import os
    p.add_argument('--azami-tcg-ms', type=float, default=os.environ.get('KEMGU_D28_TCG_MS'),
                   help='Yalnız TCG için ölçülmüş konuk bütçesi')
    a = p.parse_args()
    from qemu_arm import hizlandirici
    hiz = hizlandirici()
    sinir = a.azami_konuk_ms
    if hiz == 'tcg' and a.azami_tcg_ms is not None:
        sinir = a.azami_tcg_ms
    if a.tekrar < 1 or any(x is not None and x <= 0 for x in (a.azami_konuk_ms, a.azami_tcg_ms)):
        p.error('tekrar ve süre sınırı pozitif olmalı')
    with calisma_dizini(prefix='d28-arm-acilis-') as td:
        w = Path(td)
        ad = 'codegen'
        d = Path('build')/ad
        e = w/ad
        e.mkdir()
        if a.once:
            once = tur(e/'once',a.once,d,a.tekrar)
        sonuc = tur(e/'son', a.kaynak, d, a.tekrar, erken=sinir is not None)
        if a.once:
            assert sonuc+10<once,(once,sonuc)
        if sinir is not None:
            print(f'ARM ACILIS {hiz} konuk sınırı {sinir:g} ms', flush=True)
            assert sonuc <= sinir, (ad, hiz, sonuc, sinir)


if __name__=='__main__':
    main()
