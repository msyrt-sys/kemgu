"""Dosyalar'ın gerçek girişinde yalnız olay kaynağını değiştir. Devirleri IR'de zamanla."""
import argparse
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import bellek111
from dalga35_gezgin_kahin import IC, ODAK, satir
from hazirla import ISINMA, UYG, degis, surec_elf, zamanla
import olc
from sinir import ozet

KOK = Path(__file__).parent


def ir_denetle(s):
    for ad in ('ge_pencere_kos', 'kullanici_main'):
        govde, = re.findall(r'^define (?:internal )?i64 @'+ad+r'\(.*?^}', s, re.M | re.S)
        for cagri in ('ptr @kdl_tahliye_basla', 'i64 @kdl_tahliye_esik_sonra'):
            assert govde.count('call '+cagri+'(') == 1, (ad, cagri)
        print('IR151', ad, 'tahliye OK')


def sinir(seri, adet, adim, panel):
    sonuc = ozet('dosyalar', 'panel' if panel else 'pencere', seri, adet, adim)
    for ad, deger in sonuc.items():
        # Örnek anında süren çekirdek işi en çok bir bölge bloğu tutabilir. Geri verildiyse büyüme değildir.
        if deger != (0, 0, 0) and not (ad == 'cekirdek' and deger[2] == 0 and deger[1] <= 65584):
            raise ValueError(f'Dosyalar {ad} büyüdü {deger}')
    devir = seri[-1][-2]-seri[0][-2]
    assert devir == adet, ('tahliye sayısı', devir, adet)
    assert 0 < seri[-1][-1] < 8000, ('duraklama µs', seri[-1][-1])


def kaynak(s, adet, adim, panel):
    # Olay bekleme yerine her turda aynı dizini oku. Örneklerde gerçek çizimi
    # bitir, sonraki turun başında (güvenli noktadan sonra) önceki satırı doğrula.
    yer = 'değişken iki: mantıksal' if panel else 'değişken onceki_ileti: metin'
    s = degis(s, yer, 'değişken tur151: tam64=0;\n    '+yer)
    bekle = ('eğer sis_olay_bekle(p,3,-1) < 0 { ver 4; }' if panel else
             'eğer sis_olay_bekle(p,3,-1)<0 { ver 4; }')
    ek = (KOK/'yenile.kem.in').read_text(encoding='utf-8')
    if panel:
        ek = degis(ek, 'ge_ac(g,', 'ge_ac(&değişken g,')
        ek = degis(ek, 'ge_pencere_dizin(&değişken v,g);', '')
        ek = degis(ek, 'ge_liste(g,"/ev/veri",p)', 'ge_liste(&değişken g,"/ev/veri",p)')
        ek = degis(ek, 'ge_liste(g,g.yol,p)', 'ge_liste(&değişken g,g.yol,p)')
        ek = degis(ek, 'eğer değil ge_pencere_yenile(&m,g,&değişken v,taban) { ver 36; }',
                   'ge_iki_ciz(&değişken g,&değişken diger,sat,yari,sag);')
    olcu = degis(bellek111.BOLUM[0], 'n!=ISINMA111 ve n!=ISINMA111+ADET111',
                 '(n<ISINMA111 veya (n-ISINMA111)%ADIM151!=0)')
    return degis(s, bekle, ek)+f'''
sabit ISINMA111: tam64={ISINMA};
sabit SON151: tam64={ISINMA+adet};
sabit ADIM151: tam64={adim};
'''+olcu


def kos(arm, adet, panel=False):
    adim = 300 if adet == 6000 else 64
    s = (UYG/'dosyalar.kem').read_text(encoding='utf-8')
    kod = kaynak(s, adet, adim, panel)
    arg = ' /ev/veri /ev/bin' if panel else ' --pencere /ev/veri'
    irler = []

    def izle(ir, nesne, arm):
        irler.append(ir.read_text(encoding='utf-8'))
        zamanla(ir, nesne, arm, isinma=ISINMA)

    def derle(w, arm, ad, adet, adim, tahliye):
        yol = w/'dosyalar.kem'
        yol.write_text(kod, encoding='utf-8', newline='')
        elf = w/'d151.elf'
        with patch.object(surec_elf, 'ir_nesne', izle), patch.dict(os.environ, KEMGU_ELF_ONBELLEK='0'):
            surec_elf.derle('build/codegen', yol, elf, arm=arm)
        return elf

    def ekran(w, q, p, n):
        if not panel:
            c = SimpleNamespace(w=w, q=q, p=p)
            sec = 0 if n == 0 else ((n-ISINMA)//adim+1)%2
            # Seri ölçüm satırları da sol üst köşeye yazılır. Sağdaki seçim
            # şeridi, her örnekte karşıt renge dönmek zorunda.
            satir(c, 400, 108, '', ODAK if sec else IC, w=32)

    with TemporaryDirectory(dir='build', prefix='d151-') as tmp:
        veriler = olc.kos(Path(tmp).resolve(), arm, ['dosyalar'], adet, adim, 'bugun', hazirlayici=derle,
                          argumanlar={'dosyalar': arg}, gozlem=ekran)
    seri, = veriler.values()
    sinir(seri, adet, adim, panel)
    ir, = irler
    ir_denetle(ir)
    print('OMUR151 OK', 'panel' if panel else 'pencere', adet)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mimari', choices=('aarch64', 'x86_64'))
    ap.add_argument('--uzun', action='store_true')
    ap.add_argument('--panel', action='store_true')
    a = ap.parse_args()
    kos(a.mimari == 'aarch64', 6000 if a.uzun else 256, a.panel)
