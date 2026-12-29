"""ARM PL011/RAMFB konsolları, ISO/ZIP ve yerel DHCP/DNS tel kâhini."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import struct
import subprocess
from time import monotonic
from traceback import print_exc
from zipfile import ZIP_DEFLATED, ZipFile

from konak167 import arac, atla
from ag_arm_derle import derle
from ag_es import ES_IP, ES_MAC, KONUK_IP, EthernetEs, dhcp_secenekleri, dhcp_yanit, ethernet, ipv4, udp
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_imaj import DATA, FAT_LEN
from pcap_oku import cerceve_oku
from psf_kahin import screendump

MAC = bytes.fromhex('525400310016')
YAYIN = b'\xff' * 4
KIRA = bytes([192, 0, 2, 40])
DOGRULAMA = bytes([192, 0, 2, 7])


def iso_yap(w):
    kaynak = w / 'iso'
    (kaynak / 'ALT').mkdir(parents=True)
    veri = b'ARM ISO 9660\n' * 190
    (kaynak / 'ALT' / 'AD.TXT').write_bytes(veri)
    iso = w / 'veri.iso'
    subprocess.run(['xorriso', '-as', 'mkisofs', '-J', '--norock', '-o', iso, kaynak],
                   check=True, capture_output=True)
    kok = w / 'iso-oku.txt'
    subprocess.run(['xorriso', '-osirrox', 'on', '-indev', iso, '-extract', '/ALT/AD.TXT', kok],
                   check=True, capture_output=True)
    b = bytearray(iso.read_bytes())
    b[16*2048 + 87] ^= 1
    bozuk = w / 'bozuk.iso'
    bozuk.write_bytes(b)
    for yol in (iso, bozuk):
        with yol.open('r+b') as dosya:
            dosya.truncate(FAT_LEN * 512)
    return iso, bozuk, kok.read_bytes()


def konsol(c, q, w):
    c.komut('echo ana ekran', b'ana ekran\n')
    g, _, once = screendump(q.f, w / 'once.ppm', q.response)
    assert any(once[:g * 32 * 3])
    c.komut('ayarla KONU=ana', b'')
    c.komut('cd /ev/VERI', b'')
    c.komut('konsol sec 2', b'KONSOL etkin 2\n')
    _, _, yeni = screendump(q.f, w / 'ikinci.ppm', q.response)
    assert yeni[:g * 32 * 3] != once[:g * 32 * 3]
    c.komut('pwd', b'/\n')
    c.komut('echo $KONU', b'\n')
    c.komut('ayarla KONU=ikinci', b'')
    c.komut('konsol sec 5', b'HATA konsol listele | konsol sec 1..4\n')
    c.komut('konsol listele', b'KONSOL 1\nKONSOL 2 etkin\nKONSOL 3\nKONSOL 4\n')
    c.komut('konsol sec 1', b'KONSOL etkin 1\n')
    _, _, donen = screendump(q.f, w / 'donen.ppm', q.response)
    assert donen[:g * 32 * 3] == once[:g * 32 * 3]
    c.komut('pwd', b'/ev/VERI\n')
    c.komut('echo $KONU', b'ana\n')


def medya(c, iso, zip_veri):
    c.komut('bagla iso virtio0p4 /mnt/bozuk', b'HATA ISO birim geometrisi\n')
    c.komut('bagla iso virtio0p3 /mnt/cd', b'ISO BAGLI /mnt/cd\n')
    c.komut('cat /mnt/cd/ALT/AD.TXT', iso)
    c.komut('yaz /mnt/cd/ALT/AD.TXT koru', b'HATA bolum salt okunur\n')
    c.komut('arsiv liste /ev/VERI/IN.ZIP', f'dosya {len(zip_veri)} PARCA.TXT\n'.encode())
    c.komut('arsiv ac /ev/VERI/IN.ZIP', b'')
    c.komut('cat PARCA.TXT', zip_veri)
    c.komut('arsiv olustur CIKTI.ZIP --deflate PARCA.TXT', b'')


def cerceve(es, mac, kaynak, hedef, sp, dp, yuk):
    es.gonder(ethernet(mac, ES_MAC, 0x0800, ipv4(kaynak, hedef, 17, udp(kaynak, hedef, sp, dp, yuk))))


def sunucu(c, es):
    c.komut('ag ayarla 192.0.2.2/24 0.0.0.0', b'AG AYAR OK\n')
    c.komut('ag dhcp sunucu 192.0.2.2 8', b'HATA ag dhcp sunucu <ilk-ip> <4-86400 saniye>\n')
    c.komut('ag dhcp sunucu 192.0.2.40 8', b'DHCP SUNUCU HAZIR\n')
    for xid, tur, istek in ((110, 2, b'\x35\x01\x01\xff'),
                            (111, 5, b'\x35\x01\x03\x36\x04' + KONUK_IP + b'\x32\x04' + KIRA + b'\xff')):
        b = bytearray(240)
        b[:3] = b'\x01\x01\x06'
        struct.pack_into('!I', b, 4, xid)
        b[28:34] = ES_MAC
        b[236:240] = bytes.fromhex('63825363')
        cerceve(es, b'\xff' * 6, bytes(4), YAYIN, 68, 67, b + istek)
        p = yanit(es, 67, 68)
        sec = dhcp_secenekleri(p.yuk[8:])
        assert (p.ip_kaynak, p.ip_hedef, p.yuk[12:16], p.yuk[24:28]) == (
            KONUK_IP, YAYIN, struct.pack('!I', xid), KIRA)
        assert sec[53] == bytes([tur]) and sec[54] == KONUK_IP and sec[51] == struct.pack('!I', 8)
    c.komut('ag dns sunucu /ev/VERI/DNS.TXT', b'DNS SUNUCU KAYIT 2\n')
    c.komut('ag dns sunucu /ev/VERI/BOZUK.TXT', b'HATA DNS kayit dosyasi gecersiz\n')
    for xid, ad, tur, beklenen in ((200, b'kemgu', 1, DOGRULAMA),
                                   (201, b'kemgu', 28, bytes.fromhex('20010db8000000000000000000000007')),
                                   (202, b'yok', 1, b'')):
        soru = bytes([len(ad)]) + ad + b'\x04test\0' + struct.pack('!HH', tur, 1)
        istek = struct.pack('!6H', xid, 0x100, 1, 0, 0, 0) + soru
        cerceve(es, MAC, ES_IP, KONUK_IP, 53000, 53, istek)
        p = yanit(es, 53, 53000)
        cevap = p.yuk[8:]
        sayi, bayrak = (1, 0x8500) if beklenen else (0, 0x8503)
        assert (p.ip_kaynak, p.ip_hedef) == (KONUK_IP, ES_IP)
        assert struct.unpack_from('!6H', cevap) == (xid, bayrak, 1, sayi, 0, 0), cevap.hex()
        rr = struct.pack('!HHHIH', 0xc00c, tur, 1, 60, len(beklenen)) + beklenen if beklenen else b''
        assert cevap[12:] == soru + rr
    c.komut('ag dns sunucu kapat', b'DNS SUNUCU KAPALI\n')
    c.komut('ag dhcp sunucu kapat', b'DHCP SUNUCU KAPALI\n')


def yanit(es, sp, dp):
    son = monotonic() + 4
    while monotonic() < son:
        p = cerceve_oku(es.al(max(.01, son - monotonic())))
        if p.kaynak_port == sp and p.hedef_port == dp:
            return p
    raise AssertionError((sp, dp, 'yanıt yok'))


def istemci_esi(es):
    dhcp = []
    dns = False
    son = monotonic() + 11
    while monotonic() < son:
        ham = es.al(max(.01, son - monotonic()))
        p = cerceve_oku(ham)
        cevap = None
        if p.kaynak_port == 68 and p.hedef_port == 67:
            sec = dhcp_secenekleri(p.yuk[8:])
            dhcp.append((sec[53], p.ip_kaynak, p.ip_hedef))
            cevap = dhcp_yanit(p, ES_IP, ES_MAC, KONUK_IP, kira=6)
        elif p.hedef_port == 53:
            istek = p.yuk[8:]
            assert istek[12:] == b'\x07kontrol\x04test\0\0\x01\0\x01'
            veri = istek[:2] + struct.pack('!5H', 0x8180, 1, 1, 0, 0) + istek[12:]
            veri += struct.pack('!HHHIH', 0xc00c, 1, 1, 60, 4) + DOGRULAMA
            cerceve(es, p.kaynak, ES_IP, KONUK_IP, 53, p.kaynak_port, veri)
            dns = True
        else:
            cevap = es.yanit(ham)
        if cevap is not None:
            es.gonder(cevap)
        if dns and (b'\x03', KONUK_IP, ES_IP) in dhcp:
            assert dhcp[:2] == [(b'\x01', bytes(4), YAYIN), (b'\x03', bytes(4), YAYIN)]
            return
    raise AssertionError((dhcp, dns))


def kos(w, imaj):
    iso, bozuk, icerik = iso_yap(w)
    z = BytesIO()
    parca = b'ARM zip deflate\n' * 40
    with ZipFile(z, 'w', compression=ZIP_DEFLATED) as ar:
        ar.writestr('PARCA.TXT', parca)
    dosyalar = {'VERI': {'IN.ZIP': z.getvalue(), 'DNS.TXT': b'kemgu.test A 192.0.2.7\nkemgu.test AAAA 2001:db8::7\n',
                         'BOZUK.TXT': b'kemgu.test A 192.0.2.999\n'}}
    with EthernetEs(dizin=w) as es:
        elifler = ('-netdev', es.qemu_netdev(), '-device', 'virtio-net-device,netdev=n0,mac=52:54:00:31:00:16')
        with kabuk_ac(w / 'kos', imaj, True, dosyalar=dosyalar, bolumler=((iso, 0, DATA), (bozuk, 0, DATA)),
                     ek=elifler) as (c, q, _):
            konsol(c, q, w)
            medya(c, icerik, parca)
            sunucu(c, es)
            with ThreadPoolExecutor(max_workers=1) as havuz:
                tel = havuz.submit(istemci_esi, es)
                c.komut('ag dhcp istemci', b'DHCP IP 192.0.2.2\n')
                c.komut('cozumle kontrol.test', b'DNS 192.0.2.7\n')
                tel.result(timeout=12)
                # Tel iş parçacığı ACK'yi gönderdi. Konuk o sırada hâlâ
                # yenilemede olabilir. Eski kiraya dönmeden aynı yanıtı bekle.
                son = monotonic() + 2
                while True:
                    durum = c.komut('ag durum')
                    if durum == b'DHCP 3 ip 192.0.2.2 dns 192.0.2.1\n':
                        break
                    assert durum == b'DHCP 4 ip 192.0.2.2 dns 192.0.2.1\n' and monotonic() < son, durum
            q.call('quit')
            assert c.surec.wait(timeout=8) == 0
    with (w / 'kos/disk.img').open('rb') as disk:
        disk.seek(2 * 512 + 128 + 32)
        ilk, son = struct.unpack('<QQ', disk.read(16))
        disk.seek(ilk * 512)
        fat = Fat(disk.read((son - ilk + 1) * 512))
    assert fat.get('/VERI/PARCA.TXT') == parca
    with ZipFile(BytesIO(fat.get('/VERI/CIKTI.ZIP'))) as ar:
        assert ar.testzip() is None and ar.read('PARCA.TXT') == parca


if __name__ == '__main__':
    if not arac('xorriso'):
        atla('calistir_dalga31_arm', 'xorriso')
    with calisma_dizini(prefix='arm31par-') as td:
        sonuc = []
        ad = 'codegen'
        w = Path(td) / ad
        try:
            imaj = derle(w / 'derle', Path('build') / ad, Path('build/kem_os_comb.kem'))
            kos(w, imaj)
            print(f'ARM {ad}: konsol, ISO/ZIP, DHCP DORA/yenileme ve DNS geçti', flush=True)
        except Exception as e:
            sonuc.append((ad, repr(e)))
            print(f'ARM {ad} rc=1: {e!r}', flush=True)
            print_exc()
        assert not sonuc, sonuc
