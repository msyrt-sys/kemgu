"""İlk dilimdeki tarayıcı ve terminal çizimlerini tam görüntüyle karşılaştır."""
import os
from pathlib import Path
from signal import alarm, signal, SIGALRM
from tempfile import TemporaryDirectory
from unittest.mock import patch

import gun
from olc import degis, eslik, screendump

ADIM = (5, 6, *range(11, 39, 3))
asli = gun.kaynak
islet = gun.islet


def kaynak(s):
    s = asli(s)
    s = degis(s, 'olcu:[-1,0,-1,0,0]', 'olcu:[-1,0,-1,0,0,0]')
    yer = 'eğer t.geri!=0 veya t.sec_bas!=t.sec_son veya t.konsol.y>=adet'
    s = degis(s, yer, yer.replace('eğer ', 'eğer dizi_al(olcu,5)==1 veya '))
    yer = 'eğer adim284!=0 { masa_profil_saat(); }'
    return degis(s, yer, yer+"""
            eğer tur284==0 ve (adim284==5 veya adim284==6 veya
                (adim284>=11 ve adim284<=38 ve (adim284-11)%3==0)) {
                değişken kare284: tam64=0;
                iken kare284<2 {
                    eğer kare284==1 {
                        değişken iz284: tam64=h.iz;
                        değişken ic284: MasaIcerik=masa_fontu();
                        h.iz=0; dizi_yaz(ic284.olcu,5,1);
                        masa_hasar_ekle(&değişken h,&m,masa_dikdortgen(0,0,m.gen,m.yuk));
                        eğer değil masa_arka_ciz(&değişken h,&m,baglam) veya
                            değil masa_cubuk(&m,&h,olay+64,is,saat,durum,olcum,oturumlar,erisim.ses) { ver 78; }
                        h.iz=iz284; dizi_yaz(ic284.olcu,5,0);
                    }
                    sis_metin("RGB284 "); kag_satir(masa_izleme_sayi(2*adim284+kare284,yazi284));
                    değişken al284: mantıksal=yanlış;
                    iken değil al284 {
                        eğer sis_terminal_olay(olay,500)<0 { ver 79; }
                        al284=sis_alan(olay,0)==1 ve sis_alan(olay,3)==1 ve sis_alan(olay,1)==28;
                    }
                    kare284=kare284+1;
                }
            }
""")


def izle(w, arm, seri, c, adet):
    vurus = c.vurus

    def kare(i):
        gun.bekle('kare', seri.read_bytes, lambda b: f'RGB284 {i}\n'.encode() in b, surec=c.p)
        g, h, veri = screendump(c.q.f, w/'ekran.ppm', c.q.response)
        assert (g, h) == (1280, 800)
        vurus('ret')
        return veri

    def bas(tus):
        vurus(tus)
        if not tamam:
            for i in ADIM:
                kisa, tam = kare(2*i), kare(2*i+1)
                eslik(i, kisa, tam)
                if not tamam:
                    bozuk = bytearray(kisa)
                    bozuk[0] ^= 1
                    try:
                        eslik(i, bozuk, tam)
                    except AssertionError as e:
                        assert e.args[0] == (i, 'ilk fark', 0, 0)
                    else:
                        raise AssertionError('Tek piksel farkı kaçtı')
                tamam.append(i)

    tamam = []
    with patch.object(c, 'vurus', bas):
        sonuc = islet(w, arm, seri, c, adet)
    assert tuple(tamam) == ADIM
    print('RGB284 eşit', tamam)
    return sonuc


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    signal(SIGALRM, gun.sure_doldu)
    alarm(1200)
    with TemporaryDirectory(dir='build') as td, patch.object(gun, 'kaynak', kaynak), patch.object(gun, 'islet', izle):
        gun.kos(Path(td).resolve(), True, 6, gun.KAYNAK)
