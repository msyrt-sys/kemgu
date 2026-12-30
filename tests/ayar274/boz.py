"""Yalnız geçici ELF'i boz. Her açılışta gerçek ret nedenlerinin tümünü karşılaştır."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import ayar
from olc import degis

# Dosyalara dokunmadan okuma yolundaki birer kararı tersle.
BOZ = [
    ('n>0 ve n<=1024 { masa_sistem_coz', 'değil buyuk ve n>0 ve n<=1024 { masa_sistem_coz'),
    ('n<2 veya n>258', 'n<3 veya n>258'),
    ('a.ek_olcek=125; }\n    değilse eğer ek', 'a.ek_olcek=200; }\n    değilse eğer ek'),
    ('a.tema=sis_bayt_al(is);', 'a.tema=0;'),
    ('a.yumusak=(tema&8)!=0;', 'a.yumusak=yanlış;'),
    ('                a.parlaklik=oran; a.bos_sn=sn;', '                a.parlaklik=100; a.bos_sn=sn;'),
    ('a.ses=ayar;', 'a.ses=100;'),
    ('k.tuslar=[a,b,c];', 'k.tuslar=[a,b,1054];'),
    ('a.sistem=v;\n                    eğer kag_esit(ad,', '''a.sistem=v;
                    a.sistem.tema_otomatik=yanlış; a.sistem.tekrar_hizi=20; eğer a.sistem.saat_dakika<0 { a.sistem.oturum=yanlış; }
                    eğer kag_esit(ad,'''),
    ('a.sistem,ag) { hata(e)=>{a.bozuk=doğru;} tamam(v)=>{a.sistem=v;}',
     'a.sistem,ag) { hata(e)=>{a.bozuk=doğru;} tamam(v)=>{a.sistem=v; a.sistem.dns2=0;}'),
    ('a.olcek=o; a.tema=tema&3;', 'a.olcek=o; eğer n==3 { a.olcek=2; } a.tema=tema&3;'),
    ('bildirimler=bildirimler|MASA_AYAR_UYARI;', 'bildirimler=bildirimler|0;'),
    ('eğer adet!=1 { a.bozuk', 'eğer adet<1 { a.bozuk'),
]
BEKLENEN = {'YAZ': ['uyari'], 'OKU': 'oran otomatik hesap gorunum ekran sistem kip ag ses kisayol iptal'.split(),
            # Oturum kaybı, sıfırlamada korunması gereken alana da yansır.
            'SIFIR': ['sifir', 'koru', 'yuz'], 'BOZUK': ['varsayilan', 'bildirim']}


def main():
    s = ayar.oku(ayar.KAYNAK)
    for eski, yeni in BOZ:
        assert eski != yeni
        s = degis(s, eski, yeni)
    gercek = ayar.sonuc
    ret = {}

    def dene(yol, surec, asama, marka):
        try:
            gercek(yol, surec, asama, marka)
        except AssertionError as hata:
            assert hata.args == (BEKLENEN[asama],), (asama, hata.args)
            ret[asama] = hata.args[0]
        else:
            raise AssertionError(('Sessiz bozma', asama))

    with TemporaryDirectory(dir='build', prefix='b274-') as td:
        w = Path(td).resolve()/'arm'
        ayar.derle(w, s, True)
        with patch.object(ayar, 'sonuc', dene):
            ayar.kos(w, True)
    assert ret == BEKLENEN
    print('KIRMIZI274', len(BOZ), ret)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    main()
