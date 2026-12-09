"""Dalga 26 uygulamalarını QEMU klavye, RTC ve FAT32 kâhinleriyle sınar."""
from datetime import datetime, timedelta
from hashlib import sha256
import os
from pathlib import Path
import re
import sys

from ag_arac_kahin import komut, dinleyici_bekle
from ag_l3_kahin import ping as ping_dogrula
from ag_paket_kahin import fat_oku
from dalga12_fat import Fat
from dalga12_kahin import boot, fsck, wait_for
from duzenle_kahin import ARKA, piksel, tamam, tus
from pcap_oku import pcap_kayitlari
from program15_kahin import ProgramConsole, rtc_yolu
from surec_imaj import imajlar


class Console(ProgramConsole):
    def girdi(self, text):
        from uefi_kabuk_kahin import keys
        ozel = {':': ('slash', True), '-': ('equal', False), '&': ('6', True),
                '*': ('minus', False), '+': ('4', True), '(': ('8', True), ')': ('9', True),
                '!': ('1', True)}
        for harf in text:
            ad, shift = ozel.get(harf, keys(harf))
            tus(self, ad, shift=shift)

    def input(self, text):
        self.girdi(text+'\n')


def dosyalar(c):
    c.run('mkdir /ev/sol')
    c.run('mkdir /ev/sag')
    c.run('yaz /ev/sol/a.txt bir')
    c.run('yaz /ev/sol/b.txt iki')
    # Uygulamanın iki sütunu QMP karenin gerçek genişliğine göre yerleşir.
    from psf_kahin import screendump
    gen, _, _ = screendump(c.q.f, c.w/'iki.ppm', c.q.response)
    orta = gen//16
    def goruntu(sol, sag, sec, sag_etkin=False, ileti=''):
        satirlar = [(0, 0, '/ev/sol', 0xFFFFFF, ARKA if sag_etkin else 3158192),
                    (0, orta, '/ev/sag', 0xFFFFFF, 3158192 if sag_etkin else ARKA)]
        for panel, (bas, adlar) in enumerate(((0, sol), (orta, sag))):
            for i, yazi in enumerate(['../', *adlar]):
                etkin = (panel == int(sag_etkin) and i == sec)
                satirlar.append((i+1, bas, yazi, 0 if etkin else 0xFFFFFF,
                                 0xFFFFFF if etkin else ARKA))
        if ileti:
            satirlar.append((-1, 0, ileti, 0, 0xFFFFFF))
        piksel(c, satirlar)
    c.input('dosyalar /ev/sol /ev/sag')
    ikisi = ['a.txt  3', 'b.txt  3']
    goruntu(ikisi, [], 0)
    tus(c,'down')
    tus(c,'f5')
    goruntu(ikisi, [], 1, ileti='Diğer panele kopyala? E/H')
    tus(c,'h')
    goruntu(ikisi, [], 1)
    tus(c,'f5')
    goruntu(ikisi, [], 1, ileti='Diğer panele kopyala? E/H')
    tus(c,'e')
    goruntu(ikisi, ['a.txt  3'], 0)
    tus(c,'down')
    tus(c,'down')
    tus(c,'f6')
    goruntu(ikisi, ['a.txt  3'], 2, ileti='Diğer panele taşı? E/H')
    tus(c,'e')
    goruntu(['a.txt  3'], ikisi, 0)
    tus(c,'tab')
    tus(c,'down')
    tus(c,'delete')
    goruntu(['a.txt  3'], ikisi, 1, True, 'Seçili girdiyi sil? E/H')
    tus(c,'e')
    goruntu(['a.txt  3'], ['b.txt  3'], 0, True)
    tus(c,'q')
    tamam(c,'dosyalar',1)


def hesap(c):
    c.run('hesap (1.25+2.5)*2', b'7.5\n[hesap.elf pid=1 cikis=0]\n')
    c.run('hesap -0.005+0.001', b'-0.004\n[hesap.elf pid=2 cikis=0]\n')
    c.run('hesap 1/(2-2)', b'HATA sifira bolme\n[hesap.elf pid=3 cikis=2]\n')
    c.run('hesap 0.0009', b'HATA en cok uc ondalik basamak\n[hesap.elf pid=4 cikis=2]\n')
    metin = b'(1.25+2.5)*2 = 7.5\n-0.005+0.001 = -0.004\n'
    c.run('hesap gecmis', metin + b'[hesap.elf pid=5 cikis=0]\n')
    return metin


def saat(c):
    def gecersiz(b):
        assert b.startswith(b'HATA alarm ') and b'cikis=2]' in b, b
    c.run('baslat saat alarm 25:00', gecersiz)
    c.girdi('baslat saat geri 2')
    ilk = c.tik()
    tus(c, 'ret')
    c.expected += b'SAAT GERI 2\nSAAT BITTI\n[saat.elf pid=2 cikis=0]\nKABUK_HAZIR\n'
    wait_for(c.p, lambda: c.output() == c.expected)
    assert c.tik()-ilk >= 200
    yol = rtc_yolu(c.q)
    def rtc():
        r = c.q.call('qom-get', {'path': yol, 'property': 'date'})
        return datetime(r['tm_year']+1900, r['tm_mon']+1, r['tm_mday'],
                        r['tm_hour'], r['tm_min'], r['tm_sec'])
    hedef = rtc()+timedelta(seconds=6)
    saat_yazisi = hedef.strftime('%H:%M:%S')
    c.run('baslat saat alarm '+saat_yazisi, (
        f'SAAT ALARM {saat_yazisi}\nSAAT ALARM CALDI\n[saat.elf pid=3 cikis=0]\n'
    ).encode())
    assert hedef <= rtc()


def paket(c):
    port = 18080
    c.input(f'sunucu {port} /ev/bin &')
    dinleyici_bekle(c, port)
    wait_for(c.p, lambda: b'HTTP dinliyor 18080' in c.output())
    wait_for(c.p, lambda: c.output().endswith(b'KABUK_HAZIR\n') or b'pid=1\nKABUK_HAZIR\n' in c.output())
    assert b'paket bildirimi guncellendi' in komut(c,f'paket guncelle http://127.0.0.1:{port}')
    assert b'paket kuruldu kurulan' in komut(c,'paket kur kurulan')
    assert b'42\n' in komut(c,'kurulan 43-1')
    hatali = komut(c,'paket kur bozuk')
    assert b'paket SHA256 uyusmuyor' in hatali and b'paket hata -74' in hatali, hatali
    komut(c,'sonlandir 1')
    c.expected = c.output()

def gecmis(c):
    c.run('echo bir', b'bir\n')
    c.run('echo iki', b'iki\n')
    c.run('geçmiş', b'1 echo bir\n2 echo iki\n')
    c.run('!1', b'bir\n')
    c.run('!99', b'HATA gecmis numarasi yok\n')
    c.run('!x', b'HATA gecmis numarasi gecersiz\n')
    c.run('gecmis', b'1 echo bir\n2 echo iki\n3 echo bir\n')

def ping(c):
    ping_dogrula(c, '127.0.0.1', 5)
    c.run('ping 127.0.0.1 0 0 1000', b'HATA ping argumanlari\n[ping.elf pid=2 cikis=2]\n')


def kos(w, ad):
    uygulamalar = {}
    if ad != 'gecmis':
        uygulamalar[ad+'.elf'] = (w/'kullanici'/f'{ad}.elf').read_bytes()
    hesap_elf = None
    if ad == 'paket':
        hesap_elf = (w/'kullanici/hesapla.elf').read_bytes()
        sha = sha256(hesap_elf).hexdigest()
        liste = (f'kurulan 1 aritmetik.elf {len(hesap_elf)} {sha}\n'
                 f'bozuk 1 yanlis.elf {len(hesap_elf)} {sha}\n').encode()
        uygulamalar.update({'sunucu.elf': (w/'kullanici/sunucu.elf').read_bytes(),
                            'paketler.txt': liste, 'aritmetik.elf': hesap_elf,
                            'yanlis.elf': hesap_elf[:-1] + bytes([hesap_elf[-1] ^ 1])})
    usb, nvme, sata = imajlar(w, uygulamalar)
    ag = ('-nic', 'none')
    tel = w/'paket-tel.pcap'
    if ad == 'paket':
        ag = ('-netdev', 'user,id=n0,restrict=on', '-device', 'e1000,netdev=n0',
              '-object', f'filter-dump,id=paket,netdev=n0,file={tel}')
    elif ad == 'ping':
        ag = ('-netdev', 'user,id=n0,restrict=on', '-device', 'e1000,netdev=n0')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=ag) as (q, p, seri):
        c = Console(w, q, p, seri)
        veri = {'dosyalar': dosyalar, 'hesap': hesap, 'saat': saat, 'paket': paket,
                'gecmis': gecmis, 'ping': ping}[ad](c)
        c.shutdown()
    fat = Fat(usb[1].read())
    if ad == 'dosyalar':
        assert fat_oku(fat,'sol/a.txt') == b'bir' and fat_oku(fat,'sag/b.txt') == b'iki'
        assert 'a.txt' not in fat_oku(fat,'sag') and 'b.txt' not in fat_oku(fat,'sol')
    elif ad == 'hesap':
        assert fat_oku(fat,'.hesap-gecmis') == veri
    elif ad == 'paket':
        assert fat_oku(fat,'bin/kurulan.elf') == hesap_elf
        assert 'bozuk.elf' not in fat_oku(fat,'bin')
        assert 'yuk.tmp' not in fat_oku(fat,'paket')
        with tel.open('rb') as f:
            assert not any(p.protokol==6 and 18080 in (p.kaynak_port,p.hedef_port)
                           for p in pcap_kayitlari(f)), 'yerel HTTP Ethernet hattına çıktı'
    elif ad == 'gecmis':
        assert fat_oku(fat,'.gecmis') == b'echo bir\necho iki\necho bir\n'
    fsck(w, usb[1], f'dalga26-{ad}')
    print(f'DALGA26 UYGULAMA OK {ad}', flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), os.environ['KEMGU_DALGA26_UYGULAMA'])
