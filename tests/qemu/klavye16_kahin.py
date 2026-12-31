"""QMP tuşları, i8042 izi ve USBmon PCAP üzerinden klavyenin iki yolunu ölçer."""
import argparse
from html import unescape
import re
import struct
from pathlib import Path

from dalga12_kahin import boot, wait_for
from duzenle_kahin import tus, yaz
from surec_imaj import imajlar
from surec_kahin import SurecConsole
from yuk170 import olcum_elfi


def satir(c, metin):
    beklenen = (metin + '\n').encode()
    wait_for(c.p, lambda: beklenen in c.ser.read_bytes(), bildirim=c.ser)


def pcap_led(dosya):
    veri = dosya.read_bytes()
    assert struct.unpack_from('<I', veri, 20)[0] == 220
    i, ledler = 24, []
    while i < len(veri):
        n = struct.unpack_from('<I', veri, i + 8)[0]
        assert 64 <= n <= len(veri) - i - 16
        paket = veri[i + 16:i + 16 + n]
        if paket[8:11] == b'S\x02\x00' and paket[40:48] == bytes.fromhex('21 09 00 02 00 00 01 00'):
            assert n == 65
            ledler.append(paket[64])
        i += 16 + n
    return ledler


def turkce_q(c, tur):
    # Dikey çizgiyi boru olarak yorumlamadan ham satırı oku.
    usb = int.from_bytes(c.mem(c.symbols['kl_hid_indeksi'], 4), 'little', signed=True) >= 0
    assert usb == (tur == 'usb')
    once = c.sayi('kl_rapor_sayisi')

    def yaz_tuslari(adlar, degistirici=None):
        if degistirici:
            c.key(degistirici, True)
        for ad in adlar.split():
            c.key(ad, True)
            c.key(ad, False)
        if degistirici:
            c.key(degistirici, False)

    yaz_tuslari('o k u spc x ret')
    satir(c, 'OKU HAZIR')
    yaz_tuslari('bracket_left bracket_right semicolon i comma dot spc')
    yaz_tuslari('bracket_left bracket_right semicolon apostrophe comma dot', 'shift')
    yaz_tuslari('spc apostrophe')
    yaz_tuslari('apostrophe', 'shift')
    yaz_tuslari('i')
    yaz_tuslari('i', 'shift')
    yaz_tuslari('spc')
    yaz_tuslari('q e 7 0 8 9 minus equal bracket_right 3', 'alt_r')
    yaz_tuslari('ret')
    ilk = b'OKU HAZIR\nKABUK_HAZIR\n'
    wait_for(c.p, lambda: c.output() == c.expected+ilk)
    c.expected += ilk
    c.akis += '> oku x\n'+ilk.decode()
    yaz_tuslari('e c h o spc')
    yaz_tuslari('4', 'alt_r')
    yaz_tuslari('x ret')
    metin = r'ğüşıöç ĞÜŞİÖÇ iİıI @€{}[]\|~#'
    son = (metin+'\nKABUK_HAZIR\n').encode()
    wait_for(c.p, lambda: c.output()[len(c.expected):].endswith(b'KABUK_HAZIR\n'))
    assert c.output() == c.expected+son, (tur, c.output()[-180:].decode(errors='replace'))
    assert (c.sayi('kl_rapor_sayisi') > once) == usb
    c.expected += son
    c.akis += "> echo $x\n"+son.decode()
    c.screen()
    print('H5 Türkçe Q', tur, 'seri ve piksel OK', metin, flush=True)


def duzen(c):
    c.run('duzen us')
    yaz(c, 'echo ')
    tus(c, 'i')
    tus(c, '2', shift=True)
    tus(c, 'ret')
    satir(c, 'i@')
    tus(c, 'spc', ctrl=True)
    adres = c.sayi('EKRAN_AYNA_TABAN')
    esleme = tr_tablo()
    for kip, degistiriciler in (
        ('normal', ()), ('shift', ('shift',)), ('altgr', ('alt_r',)),
        ('shift-altgr', ('shift', 'alt_r')),
    ):
        yaz(c, 'tusum ')
        for d in degistiriciler:
            c.key(d, True)
        olu = {'3': '^', 'bracket_right': '¨', 'semicolon': '´'} if kip == 'shift-altgr' else {}
        for tus_adi, _, _, _ in esleme:
            tus(c, tus_adi)
            if tus_adi in olu:
                tus(c, 'spc')
        for d in reversed(degistiriciler):
            c.key(d, False)
        tus(c, 'ret')
        kodlar = ''.join(
            olu.get(ad) or (altgr if 'alt_r' in degistiriciler else '')
            or (shift if 'shift' in degistiriciler else normal)
            for ad, normal, shift, altgr in esleme
        )
        beklenen = ('> tusum ' + kodlar + chr(10)).encode()
        # Çıktı çizimini ve kabuk işleçlerini atlayarak ham UTF-8 satırı karşılaştır.
        try:
            wait_for(c.p, lambda: c.mem(adres, len(beklenen)) == beklenen)
        except AssertionError as exc:
            raise AssertionError((kip, c.mem(adres, len(beklenen)), beklenen)) from exc
        print(f'Türkçe Q {kip}: {len(esleme)} QMP tuşu', flush=True)


def duzen_f(c):
    # Önceki komutun KABUK_HAZIR satırı yazılırken anlık görüntü alınırsa beklenen çıktı yarım satırla başlar
    # (dalga 64 entegrasyon takımı, 2026-12-19: 'kabuk\nKABUK' + 'KABUK_HAZIR'). Önce satırın bitmesini bekle.
    wait_for(c.p, lambda: c.output().endswith(b'KABUK_HAZIR\n'))
    c.expected = c.output()
    c.run('duzen tr-f')
    adres = c.sayi('EKRAN_AYNA_TABAN')

    def denetle(olaylar, beklenen, *, f=True):
        if f:
            for ad in ('h', 'a', 'm', 'a', 'k', 'spc'):
                tus(c, ad)
        else:
            yaz(c, 'tusum ')
        for fiziksel, *modlar in olaylar:
            for mod in modlar:
                c.key(mod, True)
            tus(c, fiziksel)
            for mod in reversed(modlar):
                c.key(mod, False)
        tus(c, 'ret')
        satir = f'> tusum {beklenen}\n'.encode()
        wait_for(c.p, lambda: c.mem(adres, len(satir)) == satir)

    denetle([('q',), ('i',), ('r',), ('s',), ('e',), ('g',), ('apostrophe',),
             ('x',), ('b',), ('q', 'alt_r'), ('d', 'alt_r'), ('bracket_right', 'alt_r'),
             ('equal', 'alt_r'), ('7', 'alt_r'), ('0', 'alt_r'), ('8', 'alt_r'),
             ('9', 'alt_r'), ('minus', 'alt_r')], 'fnıiğüşöç@€~|{}[]\\')
    denetle([('caps_lock',), ('s',), ('r',), ('s', 'shift'), ('r', 'shift'), ('caps_lock',),
             ('3', 'shift', 'alt_r'), ('f',), ('bracket_left', 'alt_r'), ('d',),
             ('semicolon', 'shift', 'alt_r'), ('t',)], 'İIiıâëó')
    denetle([('s',), ('3', 'shift', 'alt_r'), ('backspace',), ('f',)], 'ia')
    for ad in ('y', 'a', 'n', 'd', 'i', 'spc', 'h', 'u', 'ret'):
        tus(c, ad)
    denetle([('caps_lock',), ('apostrophe',), ('i',), ('caps_lock',),
             ('3', 'shift', 'alt_r'), ('a',), ('bracket_right', 'shift', 'alt_r'),
             ('e',), ('semicolon', 'shift', 'alt_r'), ('o',)], 'İIâëó', f=False)
    print('Türkçe Q/F: AltGr, Caps, üç ölü tuş ve iptal', flush=True)


def tr_tablo():
    siralar = {
        0x02: '1 2 3 4 5 6 7 8 9 0 minus equal',
        0x10: 'q w e r t y u i o p bracket_left bracket_right',
        0x1e: 'a s d f g h j k l semicolon apostrophe grave_accent',
        0x2b: 'backslash z x c v b n m comma dot slash',
        0x39: 'spc',
        0x56: 'less',
    }
    qkod = {ilk+i: ad for ilk, sira in siralar.items() for i, ad in enumerate(sira.split())}
    metin = Path('belgeler/KEMGU_OS_Klavye_Duzeni.md').read_text(encoding='utf-8')
    satirlar = re.findall(r'^\| `([0-9A-F]{2})` \|([^|]+)\|([^|]+)\|([^|]*)\|$', metin, re.M)
    assert len(satirlar) == len(qkod)
    sonuc = []
    for kod, *hucreler in satirlar:
        tus_adi = qkod.pop(int(kod,16))
        degerler = [unescape(h.strip()).replace('Boşluk',' ') for h in hucreler]
        assert all(len(v) <= 1 for v in degerler)
        sonuc.append((tus_adi, *degerler))
    assert not qkod
    return sonuc


def kilit(c, tur):
    for ad in ('caps_lock', 'num_lock', 'scroll_lock', 'caps_lock', 'scroll_lock'):
        tus(c, ad)
    yaz(c, 'echo ')
    tus(c, 'kp_7')
    tus(c, 'ret')
    satir(c, '7')
    tus(c, 'num_lock')
    beklenen = [4, 6, 7, 3, 2, 0] if tur == 'ps2' else [2, 3, 7, 5, 1, 0]
    etiket = b'PS2_LED 237 ' if tur == 'ps2' else b'USB_LED 9 '
    wait_for(c.p, lambda: len(re.findall(etiket + rb'(\d+) ', c.ser.read_bytes())) >= 6)
    assert list(map(int, re.findall(etiket + rb'(\d+) ', c.ser.read_bytes())))[-6:] == beklenen
    if tur == 'usb':
        assert pcap_led(c.w / 'klavye.pcap')[-6:] == beklenen
    else:
        iz = (c.w / 'dalga12-qemu.log').read_bytes()
        assert list(map(int, re.findall(rb' ledstate (\d+)', iz)))[-6:] == beklenen
        komut = list(map(int, re.findall(rb'ps2_write_keyboard .*?val (\d+)', iz)))
        assert (243, 127) in zip(komut, komut[1:])
    print('LED', tur, beklenen, flush=True)


def ozel(c):
    pid = c.sayi('kxs_pid_son') + 1
    c.input('calistir /diskler/usb0p2/bin/tus.elf')
    satir(c, 'TUS_HAZIR')
    for ad in ('pause', 'print', 'kp_8'):
        tus(c, ad)
    satir(c, f'[tus.elf pid={pid} cikis=0]')
    kodlar = re.findall(rb'^TUS (\d+) 0 ([01]) 0$', c.ser.read_bytes(), re.M)
    assert [(int(k), int(b)) for k, b in kodlar] == [(581, 1), (311, 1), (311, 0), (328, 1), (328, 0)], kodlar


def kes(c):
    arka = c.sayi('kxs_pid_son') + 1
    on = arka + 1
    c.input('baslat /diskler/usb0p2/bin/hesap.elf uzun surekli &')
    satir(c, f'pid={arka}')
    c.input('calistir /diskler/usb0p2/bin/hesap.elf uzun surekli')
    wait_for(c.p, lambda: c.sayi('kxs_on_pid') == on)
    tus(c, 'c', ctrl=True)
    satir(c, '^C')
    satir(c, f'[hesap.elf pid={on} SONLANDIRILDI: sonlandir (kullanici)]')
    c.input('ps')
    wait_for(c.p, lambda: re.search(rf'^{arka} hazir hesap[.]elf [0-9]+$'.encode(), c.ser.read_bytes(), re.M))
    c.input('echo kabuk')
    satir(c, 'kabuk')


def ps2_say(veri):
    # `$` tamponun sonunda da eşleşir. Yarım yazılmış son sayıyı kabul etme.
    m = re.search(rb'^PS2_SAY (\d+) (\d+) (\d+)\n', veri, re.M)
    return m and tuple(map(int, m.groups()))


def tasma(c):
    c.input('girdisay 20')
    satir(c, 'PS2_SAY BASLA')
    # Halka 1023, ek kuyruk 4095 bayt tutar (kem_ps2_hw.kem). Tuşun basılışı bir bayttır.
    adet = 5600
    for i in range(0, adet, 8):
        # Küçük paketler aygıt FIFO'sunun IRQ işleyicisi tarafından boşaltılmasına izin verir.
        olaylar = [dict(type='key', data=dict(down=True, key=dict(type='qcode', data='a')))
                   for _ in range(8)]
        once = c.sayi('ps2_irq1_sayi')
        c.q.call('input-send-event', {'events': olaylar})
        wait_for(c.p, lambda: c.sayi('ps2_irq1_sayi') >= once + len(olaylar))
    # Konuk süre dolana kadar susup uyur. Çekirdek saatinin ilerlemesi donmadığını gösterir.
    bas, birak, kayip = wait_for(c.p, lambda: ps2_say(c.ser.read_bytes()), seconds=60,
                                 ilerleme=lambda _: c.sayi('kem_tik'))
    assert birak == 0 and kayip > 0 and adet - bas == kayip, (adet, bas, birak, kayip)
    c.key('a', False)
    satir(c, f'PS2_KAYIP {kayip} 0 0')
    c.input('echo halkadan sonra')
    satir(c, 'halkadan sonra')
    print('PS2 halka', adet, bas, birak, kayip, flush=True)


def surecte_birak(c):
    # Fiziksel Enter bırakmasını ön plan süreci klavyeyi devraldıktan sonra gönder.
    bos = c.bos_cerceve()
    artis = 0
    for pid in range(1, 33):
        yaz(c, 'calistir /diskler/usb0p2/bin/hesap.elf')
        c.key('ret', True)
        wait_for(c.p, lambda: c.sayi('kxs_on_pid') == pid)
        c.key('ret', False)
        # Enter kabukta basıldığından yeni süreçte bırakma olayı
        # üretilmeyebilir. Sonraki ayrı HID raporu devri doğrular.
        c.key('shift', True)
        c.key('shift', False)
        satir(c, f'[hesap.elf pid={pid} cikis=0]')
        wait_for(c.p, lambda: c.output().endswith(b'KABUK_HAZIR\n'))
        assert c.bos_cerceve() == bos
        giris = c.sayi('kxs_heap_giris')
        cikis = c.sayi('kxs_heap_cikis')
        assert c.symbols['__heap_start'] <= giris <= cikis < c.symbols['__heap_end']
        if pid > 1:
            artis += cikis - giris
    assert artis <= 64 * 1024 + 80, ('ön plan HID bırakma', artis)
    print(f'HID süreçte Enter bırakma: 31 tekrar, heap +{artis}, {bos} boş çerçeve', flush=True)


def denetleyicisiz(w):
    programlar = {p.name: p.read_bytes() for p in (w / 'kullanici').glob('*.elf')}
    # Ön PID gözleminden önce dönmesin. Enter bırakıldıktan ve Shift
    # teslim edildikten sonra özgün hesap ve normal çıkış aynen sürer.
    bas = '    değişken tekrar: tam32 = 15;'
    olay = '''    değişken p: tam64=kag_ayir(32);
    eğer p==0 { ver 3; }
    değişken teslim: mantıksal=yanlış;
    iken değil teslim {
        eğer sis_tus_bekle(p)!=0 { ver 4; }
        teslim=sis_alan(p,0)==42 ve sis_alan(p,2)==0;
    }
'''
    programlar['hesap.elf'] = olcum_elfi(w, 'hesap', [(bas, olay+bas)])
    usb, nvme, sata = imajlar(w, programlar)
    with boot(w, usb[0], nvme, sata, klavye='usb', i8042=False) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        assert b'8042 yok' in seri.read_bytes()
        c.run('echo usb', b'usb\n')
        surecte_birak(c)
    print('KLAVYE16 OK 8042 yok, USB ile giriş', flush=True)


def klavyesiz(w):
    """Ne USB klavye ne 8042: açılış seri konsol girdisiyle sürmeli (G6 SOL, 2026-12-19)."""
    import socket
    programlar = {p.name: p.read_bytes() for p in (w / 'kullanici').glob('*.elf')}
    usb, nvme, sata = imajlar(w, programlar)
    with boot(w, usb[0], nvme, sata, klavye=None, i8042=False, seri_baglanti=True) as (q, p, seri):
        wait_for(p, lambda: b'KABUK_HAZIR\n' in seri.read_bytes(), 60)
        cikti = seri.read_bytes()
        assert b'KABUK UYARI klavye yok; seri konsol girdisi' in cikti, cikti[-400:]
        assert b'USB klavye gerekli' not in cikti and b'KABUK HATA' not in cikti, cikti[-400:]
        with socket.socket(socket.AF_UNIX) as soket:
            soket.connect(str(w / 'dalga12-uart.sock'))
            soket.setblocking(False)
            veri = bytearray()

            def oku():
                try:
                    veri.extend(soket.recv(65536))
                except BlockingIOError:
                    pass
                return bytes(veri)
            for bayt in b'echo serigirdi':
                soket.sendall(bytes([bayt]))
            soket.sendall(b'\r')
            wait_for(p, lambda: b'serigirdi\n' in oku().split(b'echo serigirdi', 1)[-1], 20)
    print('KLAVYE16 OK klavyesiz, seri konsol girdisi', flush=True)


def kos(w, tur, bolum=None):
    dosyalar = {p.name: p.read_bytes() for p in (w / 'kullanici').glob('*.elf')}
    usb, nvme, sata = imajlar(w, dosyalar)
    with boot(w, usb[0], nvme, sata, klavye=tur, klavye_izi=True) as (q, p, seri):
        c = SurecConsole(w, q, p, seri)
        if bolum in (None, 'tr-q'):
            turkce_q(c, tur)
            if bolum:
                return
        c.input('donanim')
        satir(c, '8042 oztest port1 port2 85 0 0')
        # Donanım raporunun uzunluğu makinedeki PCI listesine bağlı.
        wait_for(p, lambda: c.output().endswith(b'KABUK_HAZIR\n'))
        c.expected = c.output()
        for ad, denetim in [('duzen', duzen), ('kilit', lambda c: kilit(c, tur)), ('ozel', ozel), ('kes', kes), ('tasma', tasma)]:
            if (bolum is None or ad == bolum) and (ad != 'tasma' or tur == 'ps2'):
                denetim(c)
        if bolum is None or bolum == 'duzen-f':
            duzen_f(c)
    print('KLAVYE16 OK', tur, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dizin', type=Path)
    parser.add_argument('--aygit', choices=('ps2', 'usb'))
    parser.add_argument('--senaryo', choices=('tr-q', 'duzen', 'duzen-f', 'kilit', 'ozel', 'kes', 'tasma'))
    args = parser.parse_args()
    for aygit in ([args.aygit] if args.aygit else ['ps2', 'usb']):
        kos(args.dizin.resolve(), aygit, args.senaryo)
    if not args.aygit and not args.senaryo:
        denetleyicisiz(args.dizin.resolve())
        klavyesiz(args.dizin.resolve())
