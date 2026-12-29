"""Kitaptaki KEMGU kodunu çıkarır, çalıştırır; yardım tablosunu konukla karşılaştırır."""
from surec_elf import CODEGEN
from concurrent.futures import ThreadPoolExecutor
import argparse
import html
import subprocess
from pathlib import Path

from ag_es import EthernetEs, ES_IP, ES_MAC, KONUK_IP, ethernet, ipv4, udp
from dalga12_kahin import boot, wait_for
from dalga32_kilavuz_kahin import kilavuz_kos
from dalga32_renk_kahin import DOSYALAR as RENK_DOSYALARI, renk_kos
from duzenle_kahin import piksel, tamam, tus
from surec_imaj import GUNLUK, imajlar
from surec_kahin import SurecConsole


from yardim_kayit import program_konulari, yardim_satirlari
from program_kilavuzu import denetle
from dalga33_pencere_kahin import kare
from psf_kahin import screendump


def pencere_karesi():
    # Kılavuz örneği pencerenin ortasına iki uçtan 16 piksel içeride çizgi çeker.
    x, y, en, boy = 32, 24, 256, 144
    alan = bytearray(kare([(1, x, y, en, boy)], 1, (0, 0), gen=320, yuk=200))
    bas = 3 * ((y + boy // 2) * 320 + x + 16)
    uzunluk = 3 * (en - 32)
    alan[bas:bas + uzunluk] = b'\xff' * uzunluk
    return bytes(alan)


def pencere(c):
    c.input('baslat pencere')
    beklenen = pencere_karesi()
    fark = None

    def gorundu():
        nonlocal fark
        w, h, px = screendump(c.q.f, c.w/'pencere.ppm', c.q.response)
        if w < 320 or h < 200:
            fark = f'küçük ekran {w}×{h}'
            return False
        for y in range(200):
            satir = px[y*w*3:(y*w+320)*3]
            hedef = beklenen[y*960:(y+1)*960]
            if satir != hedef:
                i = next(i for i in range(0, 960, 3) if satir[i:i+3] != hedef[i:i+3])
                fark = (f'pencere ({i//3},{y}) beklenen {hedef[i:i+3].hex()} '
                        f'görülen {satir[i:i+3].hex()}')
                return False
        return True

    try:
        wait_for(c.p, gorundu)
    except AssertionError as hata:
        raise AssertionError(f'{hata} · {fark}') from hata
    tus(c, 'a')
    tamam(c, 'pencere', 3)
    print("Pencere 320x200 piksel ve klavye OK", flush=True)


def kos(w):
    subprocess.run(['python3','tools/codex/dalga27_kilavuz.py'], check=True)
    ornekler = denetle()
    assert set(ornekler) == {'ilk', 'okuornek', 'olayornek', 'aktarornek',
                             'yankiornek', 'bekleornek', 'yakornek', 'pencere'}
    programlar={}
    # Kılavuzun tüm konularını sınamak için gerçek programları da yükle.
    konular = sorted(program_konulari())
    assert 'duzenle' in konular and 'wc' in konular
    for ad, p in [*ornekler.items(), *((ad, Path('test/kullanici', ad+'.kem')) for ad in konular)]:
        elf=w/(ad+'.elf')
        subprocess.run(['python3','tests/qemu/surec_elf.py',elf,'--kaynak',p,'--derleyici',
                        CODEGEN],check=True)
        programlar[elf.name]=elf.read_bytes()
    usb,nvme,sata=imajlar(w,programlar,dosyalar=RENK_DOSYALARI)
    with boot(w,usb[0],nvme,sata,klavye='ps2',smp=4) as (q,p,s):
        c = SurecConsole(w,q,p,s)
        son_cpu = len(q.call('query-cpus-fast')) - 1
        c.run('baslat yakornek', f'CPU {son_cpu}\n[yakornek.elf pid=1 cikis=0]\n'.encode())
        c.run('baslat ilk', b'Merhaba KEMGU\n[ilk.elf pid=2 cikis=0]\n')
        pencere(c)
        c.run('baslat okuornek', b'[okuornek.elf pid=4 cikis=2]\n')
        c.shutdown()
    es=EthernetEs()
    mac=bytes.fromhex('525400170020')
    with es,boot(w,usb[0],nvme,sata,klavye='ps2',ag_aygitlari=(
            '-netdev',es.qemu_netdev(),'-device',f'e1000,netdev=n0,mac={mac.hex(":")}')) as (q,p,s):
        c=SurecConsole(w,q,p,s)
        c.run('baslat okuornek /diskler/usb0p2/notlar/günlük.txt',GUNLUK+b'[okuornek.elf pid=1 cikis=0]\n')
        c.input('baslat olayornek')
        piksel(c,[(2,1,'Tuşa bas',65280,0x102040)])
        tus(c,'a')
        tamam(c,'olayornek',2)
        c.run('baslat aktarornek /diskler/usb0p2/notlar/günlük.txt',b'[aktarornek.elf pid=3 cikis=0]\n')
        c.run('ls /ram',b'ornek.txt\n')
        c.run('cat /ram/ornek.txt',GUNLUK)
        c.run('ag ayarla 192.0.2.2/24 192.0.2.1',b'AG AYAR OK\n')
        c.run('baslat yankiornek 127.0.0.1',b'Yanki alindi\n[yankiornek.elf pid=4 cikis=0]\n')
        # İlk konuk çerçevesinden dönüş adresini öğren, ardından program gerçekten bekleyince gönder.
        es.al(3)
        for pid,port in [(5,9119),(6,9118)]:
            ilk=s.stat().st_size
            veri=f'port {port}\n'.encode()
            def gonder():
                wait_for(p,lambda:b'UDP 9118 9119 hazir\n' in s.read_bytes()[ilk:])
                es.gonder(ethernet(mac,ES_MAC,2048,ipv4(ES_IP,KONUK_IP,17,udp(ES_IP,KONUK_IP,20100,port,veri))))
            with ThreadPoolExecutor(1) as havuz:
                cevap=havuz.submit(gonder)
                c.run('baslat bekleornek',b'UDP 9118 9119 hazir\n'+veri+f'[bekleornek.elf pid={pid} cikis=0]\n'.encode())
                cevap.result()
        son_cpu = len(q.call('query-cpus-fast')) - 1
        c.run('baslat yakornek', f'CPU {son_cpu}\n[yakornek.elf pid=7 cikis=0]\n'.encode())
        yardim=yardim_satirlari()
        assert {'bilgi','kopyala','tasi','duzen','girdisay','kesme','pci','islemci'} <= dict(yardim).keys()
        assert len(dict(yardim))==len(yardim)
        def adlari_denetle(ham):
            adlar=ham.decode().split()
            if len(set(adlar)) != len(adlar):
                raise ValueError('Kabuk aynı komutu iki kez listeledi')
            eksik = set(adlar) - dict(yardim).keys()
            fazla = dict(yardim).keys() - set(adlar)
            if eksik or fazla:
                raise ValueError(f'Kılavuzda eksik {sorted(eksik)}, kabukta yok {sorted(fazla)}')
        c.run('yardim',adlari_denetle)
        for ad,acik in yardim:
            c.run('yardim '+ad,(html.unescape(acik)+'\n').encode())
        c.run('yardim bilinmeyen',b'HATA yardim konusu bulunamadi\n')
        kilavuz_kos(c)
        renk_kos(c,ilk_pid=8)
        c.shutdown()
    print(f'BELGE15 OK {len(ornekler)} kaynak, {len(yardim)} komut',flush=True)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    kos(p.parse_args().dizin.resolve())
