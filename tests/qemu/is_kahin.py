"""Canlı iş denetimi, arka plan satırı ve QMP komut istemi kâhini."""
import argparse
from pathlib import Path
import re
import socket

from bekle import bekle, tam_seri
from boru_kahin import BoruConsole
from dalga12_kahin import boot, wait_for
from dalga32_oncelik_kahin import oncelik_kos
from dalga32_sinyal_kahin import sinyal_kos
from dalga32_zaman_kahin import zaman_kos
from duzenle_kahin import yaz
from psf_kahin import kabuk_goruntu, karsilastir, screendump
from surec_imaj import imajlar
from yuk170 import olcum_elfi, uyuyan, yerel_yuk


def kos(w):
    uygulamalar = {ad: (w / 'kullanici' / ad).read_bytes()
                   for ad in ('hesap.elf', 'sinyal.elf')}
    # İki işi de yerel UDP eşinin işareti serbest bırakır. Duraklatma
    # ve ekran denetiminde geçen süre dinleyiciyi sonlandırmasın.
    uygulamalar['isden.elf'] = olcum_elfi(w, 'isden', [
        ('eğer sis_bekle_coklu(p,1,15000)!=1 { ver 3; }',
         '''değişken hazir: tam64=0;
    iken hazir==0 { hazir=sis_bekle_coklu(p,1,15000); }
    eğer hazir!=1 { ver 3; }'''),
    ])
    uygulamalar['surecden.elf'] = uyuyan(w)
    usb, nvme, sata = imajlar(w, uygulamalar | yerel_yuk(w))
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as ayir:
        ayir.bind(('127.0.0.1',0))
        port = ayir.getsockname()[1]
    aygitlar = ('-netdev', f'user,id=n0,restrict=on,hostfwd=udp:127.0.0.1:{port}-10.0.2.15:9123',
                '-device','e1000,netdev=n0')
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as ag, boot(
            w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=aygitlar) as (q,p,seri):
        c = BoruConsole(w,q,p,seri)

        def cikti(metin, komut=''):
            c.expected += metin.encode()
            c.akis += ('> ' + komut + '\n' if komut else '') + metin
            tam_seri('iş denetimi',c.output,c.expected,p,15)

        def ekran(girdi):
            def fark():
                gen, yuk, gercek = screendump(q.f,w/'is-kabuk.ppm',q.response)
                return karsilastir(gercek,kabuk_goruntu(c.akis,girdi,gen=gen,yuk=yuk),gen)
            bekle(f'Arka plan ve etkin girdi {girdi!r}',fark,lambda v:v[0]==0,sure=7,surec=p)

        def bekleyen(no,pid,ad):
            def denetle(veri):
                assert re.fullmatch(fr'\[{no}\] {ad}\.elf (?:uyuyor|hazir|kosuyor|girdi) pid={pid}\n'.encode(), veri), veri
            return denetle

        c.run('ag ayarla 10.0.2.15/24 10.0.2.2',b'AG AYAR OK\n')
        def dinle(komut, pid):
            c.input(komut)
            # Gerçek sırayı görüntü kâhinine de taşı. Yinelenen ya da
            # eksik satırlar iki olası tam yanıttan birini oluşturamaz.
            izin = (f'pid={pid}\nKABUK_HAZIR\nIS HAZIR\n', f'pid={pid}\nIS HAZIR\nKABUK_HAZIR\n')
            son = bekle('İş ve kabuk hazır', lambda: c.output()[len(c.expected):],
                        lambda b: b in (izin[0].encode(), izin[1].encode()), surec=p)
            cikti(son.decode(), komut)

        dinle('isden&', 1)
        c.run('isler',bekleyen(1,1,'isden'))
        girdi = 'echo korundu'
        yaz(c,girdi)
        ekran(girdi)
        ag.sendto(b'git',('127.0.0.1',port))
        cikti('arka çıktı\n[1] isden.elf bitti cikis=7\n')
        ekran(girdi)
        c.vurus('ret')
        cikti('korundu\nKABUK_HAZIR\n',girdi)
        c.run('isler',b'[1] isden.elf bitti pid=1\n')
        c.run('on 1',b'[isden.elf pid=1 cikis=7]\n')
        c.run('echo $?',b'7\n')
        c.run('isler')

        komut = 'calistir /diskler/usb0p2/bin/isden.elf tus &'
        dinle(komut, 2)
        c.input('on 2')
        wait_for(p,lambda:c.sayi('kxs_on_pid')==2)
        c.vurus('z','ctrl')
        cikti('[2] durdu\nKABUK_HAZIR\n','on 2')
        c.run('isler',b'[2] isden.elf durdu pid=2\n')
        c.run('arka 2')
        c.run('arka 2',b'HATA is durmuyor\n')
        c.run('isler',bekleyen(2,2,'isden'))
        c.input('onplan %2')
        wait_for(p,lambda:c.sayi('kxs_on_pid')==2)
        ag.sendto(b'git',('127.0.0.1',port))
        cikti('ONPLAN TUS\n','onplan %2')
        c.vurus('k')
        cikti('TUS k\n[isden.elf pid=2 cikis=0]\nKABUK_HAZIR\n')

        c.run('hesap uzun surekli &',b'pid=3\n')
        c.run('isler',bekleyen(3,3,'hesap'))
        c.run('sonlandir %3')
        c.run('isler',b'[3] hesap.elf sonlandi pid=3\n')
        c.run('onplan %3',b'[hesap.elf pid=3 SONLANDIRILDI: sonlandir (kullanici)]\n')
        c.run('echo $?',b'143\n')
        c.run('onplan %3',b'HATA is bulunamadi\n')
        c.run('sonlandir %0',b'HATA is bulunamadi\n')
        c.run('arka 0',b'HATA is bulunamadi\n')
        c.run('isler')
        sinyal_kos(c)
        oncelik_kos(c)
        zaman_kos(c)
        c.shutdown()
    print('IS DENETIMI OK tamamlanan/canlı iş, QMP klavye ve istem pikselleri',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    kos(p.parse_args().dizin.resolve())
