"""G191 ortak denetimlerinin önceki iddialarını ve bağımsız çağrıyı koru."""
from unittest.mock import patch

from genis116 import hedefler, plan, paylasilan
from make_tarifleri import Tarif
import tekrar


def kapsam():
    # Elmas iki ayrı yoldan aynı yaprağa iner. İş kopyalanırsa iki,
    # bağlantıları kesilirse sıfır çağrı görülmeli.
    hedef = 'dalga62-konak'
    yol = 'tests/drivers/tarayici/envanter.py'
    komut = 'python3 -B ' + yol
    t = {hedef: Tarif(('sol', 'sag'), 1, ''),
         'sol': Tarif(('yaprak',), 2, ''), 'sag': Tarif(('yaprak',), 3, ''),
         'yaprak': Tarif((), 4, komut)}
    with patch.object(tekrar, 'veritabani_oku', return_value=''), \
            patch.object(tekrar, 'tarifleri_ayir', return_value=t):
        def say():
            return tekrar.oku('Makefile')[hedef, yol, 'betik döngüsü', 'varsayılan']
        assert say() == 1
        t[hedef] = Tarif(('sol', 'sag'), 1, komut)
        assert say() == 2
        t[hedef] = Tarif((), 1, '')
        assert say() == 0

def denetle():
    kapsam()
    adlar = hedefler()
    sira = plan(adlar)
    assert set(sira) == set(adlar)
    assert plan(['dalga53-arm']) == {'dalga53-arm': []}
    assert set(sira['dalga62-qemu']) == {'dalga62-'+k for k in ('duzen', 'etkilesim', 'belge')}
    rtc = 'calistir_bm_x86_rtc_'
    assert set(sira[rtc+'stres']) == {rtc+str(i) for i in range(1, 11)}
    ortak = {'dalga43-'+k for k in ('arm ayarlar oturum cop gop tarayici galeri gorev '
                                    'arama etkiler kisayol bildirim kilit').split()}
    assert ortak <= set(sira['dalga43-kilavuz'])
    assert ortak | {'dalga43-'+k for k in ('profil', 'baski', 'cokme')} <= set(sira['dalga43-kapilari'])
    for k in ('dalga61-envanter', 'dalga62-konak', 'dalga63-konak'):
        assert 'dalga60-envanter' in sira[k]
    assert 'dalga59-envanter' in sira['dalga60-envanter']
    assert sira['dalga53-arm'] == ['dalga56-arm']
    tamam = set()
    for ad, once in sira.items():
        assert set(once) <= tamam
        pay, ek = paylasilan(ad, once, tamam)
        assert pay == once
        if ad == 'dalga53-arm':
            assert ek == ['_dalga53-arm-ilk']
        else:
            assert ek[-1] == ad and ek.count('-o') == len(once)
        for eksik in once:
            pay, ek = paylasilan(ad, once, tamam-{eksik})
            assert eksik not in pay and eksik not in ek and ek[-1] == ad
        tamam.add(ad)
    print('G191', len(sira), 'hedef,', sum(map(len, sira.values())), 'ortak önkoşul, eksik kanıt yeniden koşulur')


if __name__ == '__main__':
    denetle()
