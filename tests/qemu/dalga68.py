"""Dalga 68. Her derleyici kendi geçici dizininde ve kendi QEMU'sunda koşar."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from hashlib import sha256
import struct

import sys
# Windows CI: Makefile'daki PYTHONPATH ':' ayracıyla yazılı, Windows Python ';' bekler. Yolları burada ekle.
_KOK = Path(__file__).resolve().parents[2]
for _d in ("tests/qemu", "tests/drivers/disk", "tools/codex"):
    if str(_KOK / _d) not in sys.path:
        sys.path.insert(0, str(_KOK / _d))
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot, fsck, wait_for, QmpKapandi
from dalga41_kur_qemu import HEDEF_SEKTOR, acilis_konsolu, bolumler, imaj, komut, ozet
from dalga51_yuva import kayit
from surec_imaj import dosyali_fat
from uefi_imaj import hazirla_uefi

AYAR = b'cekirdek_yuvasi=otomatik\n'
KAPALI = dict(klavye='ps2', ag_aygitlari=('-nic', 'none'))


def ortam(w, yuvalar=None, indir=None):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    ozel = Ed25519PrivateKey.generate()
    acik = ozel.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    efi, elf = w/'esp/EFI/BOOT/BOOTX64.EFI', w/'k.elf'
    imza = b''
    for i, veri in enumerate((efi.read_bytes(), AYAR, elf.read_bytes()), 1):
        h = struct.pack('<8sHHIQQ32s', b'KEMUPD1', 1, 62, 0, i, len(veri), sha256(veri).digest())
        imza += h + ozel.sign(h)
    hazirla_uefi(w/'ilk.img', efi, elf, tani_ayar=AYAR, panik=True, kur_imza=imza,
                 yayinci_anahtari=acik, esp_yuvalar=yuvalar, guncel_indir=indir)
    dosyali_fat(w/'veri.fat', {'eski': {'koru.txt': b'koru'}})
    usb, _ = gpt(w/'usb.img', [(w/'ilk.img', 2048, ESP), (w/'veri.fat', 0, DATA)])
    sata, _, _ = gpt(w/'bagli.img', [(w/'veri.fat', 0, DATA)]*3)
    return usb, imaj(w, 'hedef.img', HEDEF_SEKTOR), sata, imza, ozel


def kur(w, args):
    usb, nvme, sata, imza, _ = ortam(w)
    once = ozet(nvme.disk), ozet(sata.disk)
    with boot(w, usb, nvme, sata, **KAPALI) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        for ad, hata in [('nvme0', b'onay gerekli'), ('usb0 --evet', b'acilis diskine'),
                         ('sata0 --evet', b'bagli bolum'), ('--sil sata0', b'bagli bolum')]:
            cevap = komut(c, 'kur '+ad)
            assert hata in cevap, (ad, cevap)
        assert once == (ozet(nvme.disk), ozet(sata.disk))
        c.input('kur nvme0 --evet')
        wait_for(p, lambda: b'KUR ASAMA VERI' in s.read_bytes() or b'KABUK HATA' in s.read_bytes(), seconds=120)
        assert b'KUR ASAMA GECICI' in s.read_bytes(), s.read_bytes()[-400:]
        try:
            q.call('quit')
        except QmpKapandi:
            pass
        assert p.wait(timeout=10) == 0
    with nvme.disk.open('rb') as f:
        assert f.read(512) == bytes(512)
        f.seek(2048*512)
        assert Fat(f.read(usb.count*512)).get('/EFI/KEMGU/KUR.IMZ') == imza
    with boot(w, usb, nvme, sata, **KAPALI) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        sonuc = komut(c, 'kur nvme0 --evet')
        assert b'KUR TAMAM' in sonuc, sonuc
    esp, sistem, _, veri = bolumler(nvme.disk)
    fat = Fat(esp.read())
    assert fat.get('/EFI/KEMGU/KUR.IMZ') == imza
    assert fat.get('/EFI/KEMGU/AYAR.TXT') == AYAR
    assert fat.get('/EFI/KEMGU/KEMGU.EFI') == (w/'esp/EFI/BOOT/BOOTX64.EFI').read_bytes()
    assert 'KEMGU.TMP' not in fat.get('/EFI/KEMGU')
    assert sistem.read().startswith((w/'k.elf').read_bytes())
    assert ozet(sata.disk) == once[1]
    for bolum in (esp, veri):
        fsck(w, bolum, f'kur-{bolum.no}')


def kurulu(w, **ayar):
    usb, nvme, sata, _, ozel = ortam(w, **ayar)
    with boot(w, usb, nvme, sata, **KAPALI) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        sonuc = komut(c, 'kur nvme0 --evet')
        assert b'KUR TAMAM' in sonuc, sonuc
    return nvme, sata, bolumler(nvme.disk)[0], ozel


def boz(esp, ad, ofset=0):
    fat = Fat(esp.read())
    k, boy, dizin = fat.get('/EFI/KEMGU')[ad]
    assert not dizin and 0 <= ofset < min(boy, 512)
    with esp.disk.open('r+b') as f:
        pos = (esp.start + fat.first + (k-2)*fat.spc)*512 + ofset
        f.seek(pos)
        v = f.read(1)[0]
        f.seek(pos)
        f.write(bytes([v ^ 1]))


def yuva(w, args):
    from http.server import ThreadingHTTPServer
    from threading import Thread
    from dalga51_guncel import Sunucu
    from surec_elf import derle
    from acilis_kaydi import icerik
    derle(args.derleyici, Path('test/kullanici/indir.kem'), w/'indir.elf')
    elf = (w/'k.elf').read_bytes()
    aday = elf + b'KEMGU 68'
    kapasite = (len(aday)+511)//512*512
    yuvalar = ((elf, kayit(1, len(elf), 0, 2)), (elf.ljust(kapasite, bytes(1)), kayit(1, kapasite, 0, 3)))
    nvme, sata, esp, ozel = kurulu(w, yuvalar=yuvalar, indir=(w/'indir.elf').read_bytes())
    govde = struct.pack('<I16sI32s', 1, b'CEKIRDEK.ELF', len(aday), sha256(aday).digest()) + aday
    h = struct.pack('<8sHHIQQ32s', b'KEMUPD2', 1, 62, 0, 2, len(govde), sha256(govde).digest())
    sec = dict(acilis='nvme', xhci=False, klavye='ps2')
    with ThreadingHTTPServer(('127.0.0.1', 0), Sunucu) as web:
        web.istekler = []
        web.paket = h + ozel.sign(h) + govde
        t = Thread(target=web.serve_forever)
        t.start()
        try:
            ag = ('-netdev', f'user,id=n0,restrict=on,guestfwd=tcp:10.0.2.100:80-cmd:nc -N 127.0.0.1 {web.server_port}',
                  '-device', 'e1000,netdev=n0')
            with boot(w, nvme, nvme, sata, **sec, ag_aygitlari=ag) as (q, p, s):
                c = acilis_konsolu(w, q, p, s)
                assert b'ACILIS_BOLUMU /diskler/nvme0p1' in s.read_bytes()
                assert b'KEMGU EFI ESP A IMI' in s.read_bytes()
                assert b'AG AYAR OK' in komut(c, 'ag ayarla 10.0.2.15/24 10.0.2.2')
                sonuc = komut(c, 'guncelle http://10.0.2.100/iyi')
                assert b'GUNCELLE ESP HAZIR 2' in sonuc, sonuc
            assert web.istekler == ['/iyi']
        finally:
            web.shutdown()
            t.join()
    def denetle(kalan, durum):
        fat = Fat(esp.read())
        assert icerik(fat, 'efi/kemgu/yuva-b.dat') == kayit(2, len(aday), kalan, durum)
        assert icerik(fat, 'efi/kemgu/kern-a.elf') == elf
    denetle(2, 1)
    assert icerik(Fat(esp.read()), 'efi/kemgu/kern-b.elf') == aday.ljust(kapasite, bytes(1))
    shutil.copyfile(nvme.disk, w/'deneme.img')
    with boot(w, nvme, nvme, sata, **sec, ag_aygitlari=('-nic', 'none')) as (q, p, s):
        acilis_konsolu(w, q, p, s)
        assert b'GUNCELLE ESP SAGLIKLI 2' in s.read_bytes()
    denetle(0, 2)
    shutil.copyfile(w/'deneme.img', nvme.disk)
    boz(esp, 'KERN-B.ELF')
    for kalan, durum in ((1, 1), (0, 1), (0, 3)):
        with boot(w, nvme, nvme, sata, **sec, ag_aygitlari=('-nic', 'none')) as (q, p, s):
            acilis_konsolu(w, q, p, s)
            assert b'KEMGU EFI ESP A IMI' in s.read_bytes()
            assert (b'ESP ELF HATA' if durum == 1 else b'ESP GERI DONUS') in s.read_bytes()
        denetle(kalan, durum)


def dogrula(w, args):
    nvme, sata, esp, _ = kurulu(w)
    def dene(beklenen):
        with boot(w, nvme, nvme, sata, acilis='nvme', xhci=False, **KAPALI) as (q, p, s):
            c = acilis_konsolu(w, q, p, s)
            sonuc = komut(c, 'kur dogrula')
            assert beklenen in sonuc, sonuc
            assert (b'KUR DOGRULA OK' in sonuc) == (beklenen == b'KUR DOGRULA OK')
    dene(b'KUR DOGRULA OK')
    boz(esp, 'KUR.IMZ', 64)
    dene(b'Ed25519 imzasi gecersiz')
    boz(esp, 'KUR.IMZ', 64)
    boz(esp, 'AYAR.TXT', 2)
    dene(b'SHA-256 ozeti gecersiz')


def cokme(w, args):
    import re
    from dalga47_rapor import imaj_hazirla
    e, esp, nvme, sata = imaj_hazirla(w, "tani", tani=True, panik=True)
    def tetikle(c):
        # Panik klavye kesmelerini durdurur. Enter'ın bırakılmasını bekleme.
        from uefi_kabuk_kahin import keys
        for harf in 'kesme sina':
            c.vurus(keys(harf)[0])
        c.tus_gonder('ret', True)
    # Yalnız ayrılmış dosyanın ilk sektörüne yazmayı reddet.
    fat = Fat(esp.read())
    ilk, boy, _ = fat.get('/EFI/KEMGU')['PANIK.TXT']
    assert boy == 4096
    lba = esp.start + fat.first + (ilk-2)*fat.spc
    kural = e/'panik.blkdebug'
    kural.write_text('[inject-error]\nevent = "none"\niotype = "write"\n'
                     f'sector = "{lba}"\nerrno = "5"\n', encoding='ascii')
    with boot(e, esp, nvme, sata, disk_hatasi=('usb', kural), **KAPALI) as (q, p, s):
        c = acilis_konsolu(e, q, p, s)
        assert b'kayit yok' in komut(c, 'cokme rapor')
        tetikle(c)
        wait_for(p, lambda: b'PANIK ONCEKI GUNLUK' in s.read_bytes() and
                 'HLT=1' in q.call('human-monitor-command', {'command-line': 'info registers'}), seconds=25)
        assert s.read_bytes().count(b'PANIK ONCEKI GUNLUK') == 1
        assert b'PANIK.TXT yazildi' not in s.read_bytes()
    assert Fat(esp.read()).get('/EFI/KEMGU/PANIK.TXT') == bytes(4096)
    with boot(e, esp, nvme, sata, **KAPALI) as (q, p, s):
        c = acilis_konsolu(e, q, p, s)
        tetikle(c)
        wait_for(p, lambda: b'PANIK.TXT yazildi' in s.read_bytes(), seconds=20)
    dosya = '/EFI/KEMGU/PANIK.TXT'
    b = Fat(esp.read()).get(dosya)
    assert len(b) == 4096 and b[4094] == 49
    assert b.startswith(b'PANIK\nSMP DURUS DENEYI\n')
    assert re.search(rb'RSP [0-9a-f]{16} RBP [0-9a-f]{16} CR3 [0-9a-f]{16}', b)
    assert b'KABUK_HAZIR' in b
    uyari = 'KABUK UYARI önceki açılış çöktü: SMP DURUS DENEYI'.encode()
    for ilk in (True, False):
        with boot(e, esp, nvme, sata, **KAPALI) as (q, p, s):
            c = acilis_konsolu(e, q, p, s)
            assert s.read_bytes().count(uyari) == int(ilk)
            assert b'SON COKME SMP DURUS DENEYI' in komut(c, 'sistem durum')
            cevap = komut(c, 'cokme rapor')
            assert b[:4094].rstrip() in cevap, cevap[:120]
        assert Fat(esp.read()).get(dosya) == b[:4094] + b' \n'
    fsck(e, esp, 'panik')


class KabukGozetici:
    """QEMU konak gözetçisi. Çalışmayan sanal makinede süreyi dondurur."""

    def __init__(self, konsol, esik=90):
        from time import monotonic
        self.c = konsol
        self.esik = esik
        self.saat = monotonic
        self.son = self.saat()
        self.tur = konsol.sayi('kabuk_canli')
        self.tik = konsol.tik()
        self.tani = None

    def yokla(self):
        if self.tani is not None:
            return self.tani
        if not self.c.q.call('query-status')['running']:
            self.son = self.saat()
            return None
        tur = self.c.sayi('kabuk_canli')
        tik = self.c.tik()
        simdi = self.saat()
        if tur != self.tur:
            self.son, self.tur, self.tik = simdi, tur, tik
        elif simdi - self.son >= self.esik:
            self.tani = dict(kabuk_turu=tur, ilk_tik=self.tik, son_tik=tik)
            print('GOZETICI kabuk ilerlemiyor', self.tani, flush=True)
            self.c.q.call('system_reset')
        return self.tani


def gozet(w, args):
    from surec_imaj import imajlar
    from bekle import bekle
    usb, nvme, sata = imajlar(w, {})
    with boot(w, usb[0], nvme, sata, yeniden_ac=True, **KAPALI) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        g = KabukGozetici(c, esik=2)
        ilk = g.tur
        assert b'canli' in komut(c, 'echo canli')
        assert g.yokla() is None and g.tur > ilk
        # PS/2 sınaması kabuk tüketicisini durdurur. LAPIC ilerlemeyi sürdürür.
        c.input('girdisay 15')
        wait_for(p, lambda: b'PS2_SAY BASLA' in s.read_bytes())
        tani = bekle('kabuk nöbeti', g.yokla, sure=8, aralik=.1, surec=p)
        assert tani['son_tik'] > tani['ilk_tik']
        wait_for(p, lambda: s.read_bytes().count(b'KEMGU-OS kabuk v0') == 2
                 and s.read_bytes().endswith(b'KABUK_HAZIR\n'), seconds=70)
        assert g.yokla() == tani


def dayaniklilik(w, args):
    from time import monotonic
    from omur_kahin import sayaclar
    from surec_elf import derle
    from surec_imaj import imajlar
    from surec_kahin import SurecConsole
    basla = monotonic()
    derle(args.derleyici, Path('tests/qemu/omur_konuk.kem'), w/'omur.elf')
    betik = (b'cd /ev\n'*24 + b'echo tur68\n')*20 + Path('tests/drivers/karisik.ks').read_bytes()
    usb, nvme, sata = imajlar(w, {'omur.elf': (w/'omur.elf').read_bytes(), 'yuk.ks': betik})
    ag = ('-netdev', 'user,id=n0,restrict=on', '-device', 'e1000,netdev=n0')
    with boot(w, usb[0], nvme, sata, ag_aygitlari=ag, klavye='ps2') as (q, p, seri):
        c = SurecConsole(w, q, p, seri)

        def tur():
            pid = c.sayi('kxs_pid_son')
            yanit = komut(c, 'calistir -e /ev/bin/yuk.ks')
            assert yanit.count(b'tur68\n') == 20, yanit[-200:]
            assert b'KARISIK_OK' in yanit, yanit[-200:]
            for kip in ('surec', 'dosya', 'tcp'):
                assert f'OMUR {kip} 5\n'.encode() in yanit, yanit[-200:]
            assert c.sayi('kxs_pid_son') == pid + 8
            wait_for(p, lambda: c.mem(c.symbols['ag_tcp_etkin'], 4) == bytes(4), seconds=10)
            fd = komut(c, 'ps -kaynak')
            assert fd.splitlines() == [b'PID DURUM AD DILIM CPU_US BELLEK FD AGIRLIK', b'KABUK_HAZIR'], fd
            return wait_for(p, lambda: sayaclar(c, bosta=True), seconds=10)

        tur()
        ilk = tur()
        bas = monotonic()
        adet = 0
        while adet < 4 or monotonic()-bas < args.sure:
            son = tur()
            adet += 1
            assert son == ilk, (adet, ilk, son)
        print('DAYANIKLILIK', adet*500, 'komut', ilk, son, 'FD 0', monotonic()-basla, flush=True)
        c.expected = c.output()
        c.shutdown()
    fsck(w, usb[1], 'dayaniklilik')


def durum(w, args):
    import re
    from surec_imaj import imajlar
    usb, nvme, sata = imajlar(w, {})
    with boot(w, usb[0], nvme, sata, **KAPALI) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        assert b'HATA' in komut(c, 'sistem yok')
        ilk = 0
        for _ in range(2):
            bos = c.bos_cerceve()
            veri = komut(c, 'sistem durum')
            m = re.search(rb'CALISMA ms (\d+)\nSAYFA bos kullanilan tepe (\d+) (\d+) (\d+)', veri)
            assert m, veri
            ms, serbest, kullanim, tepe = map(int, m.groups())
            assert ms > ilk and serbest == bos and 0 < kullanim <= tepe, (veri, bos)
            ilk = ms
            assert b'KAYNAK surec fd soket 0 0 0' in veri
            assert b'AG rx tx dusen 0 0 0' in veri and b'SON COKME yok' in veri


def saat(w, args):
    import re
    from surec_imaj import imajlar
    usb, nvme, sata = imajlar(w, {})
    with boot(w, usb[0], nvme, sata, **KAPALI) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        cevap = komut(c, 'sistem saat')
        assert b'TSC HPET RTC 0 0 0' in cevap, cevap
        ilk = c.tik()
        wait_for(p, lambda: c.tik() >= ilk + 250, seconds=20)
        cevap = komut(c, 'sistem saat')
        veri = re.search(rb'TSC HPET RTC (\d+) (\d+) (\d+)\nRTC duzeltme ms (-?\d+)', cevap)
        assert veri, cevap
        tsc, hp, rtc, fark = map(int, veri.groups())
        assert hp >= 2000 and abs(tsc-hp) <= hp//10 and rtc % 1000 == 0, cevap
        assert fark == rtc-tsc and abs(rtc-hp) <= 1100, cevap
        print(cevap.decode(), flush=True)
    with boot(w, usb[0], nvme, sata, qemu_ek=('-no-hpet',), **KAPALI) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        assert b'HPET veya TSC yok' in komut(c, 'sistem saat')


def ag_sina(w, args, model, denetim=None):
    from time import monotonic
    from threading import Event, Thread
    from ag_es import EthernetEs, ES_IP, ES_MAC, KONUK_IP, dhcp_secenekleri, dhcp_yanit
    from ag_es import dns_a_yanit, ethernet, ipv4, udp
    from pcap_oku import cerceve_oku
    from surec_imaj import imajlar
    e = w/model
    e.mkdir()
    for ad in ('esp', 'k.elf'):
        (e/ad).symlink_to(w/ad)
    usb, nvme, sata = imajlar(e, {})
    mac = '52:54:00:68:00:01'
    dur = Event()
    kapali = Event()
    dns, tcp = [], []
    hata, olay, kesif = [], [], []
    with EthernetEs() as es:
        def hizmet():
            try:
                while not dur.is_set():
                    try:
                        ham = es.al(.1)
                    except TimeoutError:
                        continue
                    v = cerceve_oku(ham)
                    yanit = None
                    if (v.kaynak_port, v.hedef_port) == (68, 67):
                        b = v.yuk[8:]
                        sec = dhcp_secenekleri(b)
                        if sec[53] == bytes([1]):
                            assert b[12:16] == bytes(4)
                            if kapali.is_set():
                                kesif.append(monotonic())
                        elif 50 in sec:
                            assert sec[50] == KONUK_IP and sec[54] == ES_IP
                            olay.append('ack')
                        else:
                            assert b[12:16] == KONUK_IP and 54 not in sec
                            if v.ip_hedef == ES_IP:
                                assert v.hedef == ES_MAC
                                olay.append('t1')
                            else:
                                assert v.ip_hedef == bytes([255])*4
                                olay.append('t2')
                        if not kapali.is_set():
                            yanit = dhcp_yanit(v, ES_IP, ES_MAC, KONUK_IP, 8, (ES_IP,))
                    elif v.hedef_port == 53:
                        dns.append(monotonic())
                        veri = dns_a_yanit(v.yuk[8:], bytes([198, 51, 100, 17]), 3)
                        cevap = udp(ES_IP, KONUK_IP, 53, v.kaynak_port, veri)
                        yanit = ethernet(v.kaynak, ES_MAC, 2048, ipv4(ES_IP, KONUK_IP, 17, cevap))
                    elif v.protokol == 6:
                        tcp.append(v)
                    else:
                        yanit = es.yanit(ham)
                    if yanit:
                        es.gonder(yanit)
            except Exception as exc:
                hata.append(exc)

        t = Thread(target=hizmet)
        t.start()
        try:
            aygit = ('-netdev', es.qemu_netdev(), '-device', f'{model},id=nic,netdev=n0,mac={mac}')
            with boot(e, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=aygit) as (q, p, s):
                c = acilis_konsolu(e, q, p, s)

                def kira():
                    return int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little')

                wait_for(p, lambda: kira() == 3, seconds=15)
                assert b'AG DURUM bagli' in komut(c, 'ag durum')
                if denetim:
                    return denetim(c, kira, olay, dns, es, mac, tcp)
                wait_for(p, lambda: 't1' in olay and kira() == 3, seconds=10)
                kapali.set()
                wait_for(p, lambda: len(kesif) >= 3, seconds=20)
                assert olay.count('t1') >= 2 and olay[-1] == 't2', olay
                assert kira() == 1
                cevap = komut(c, 'ag durum')
                assert b'ip 0.0.0.0 dns 0.0.0.0' in cevap and b'AG DURUM ip-yok' in cevap, cevap
                aralar = [b-a for a, b in zip(kesif, kesif[1:])]
                assert .6 < aralar[0] < 1.6 and 1.6 < aralar[1] < 3, aralar
                kapali.clear()
                wait_for(p, lambda: kira() == 3, seconds=12)
                assert olay.count('ack') >= 2
                assert b'ip 192.0.2.2' in komut(c, 'ag durum')
                print(model, olay, aralar, flush=True)
        finally:
            dur.set()
            t.join()
            if hata:
                raise hata[0]


def kira(w, args):
    for model in ('e1000', 'virtio-net-pci'):
        ag_sina(w, args, model)


def baglanti(w, args):
    for model in ('e1000', 'virtio-net-pci'):
        ag_sina(w, args, model, kesinti)


def kesinti(c, kira, olay, dns, es, mac, tcp):
    from ag_es import TcpEs
    from time import monotonic
    q, p = c.q, c.p

    def cozum():
        yanit = komut(c, 'cozumle ornek.test')
        assert b'198.51.100.17' in yanit, yanit

    cozum()
    cozum()
    assert len(dns) == 1, dns
    wait_for(p, lambda: monotonic() > dns[0]+3.1, seconds=6)
    cozum()
    assert len(dns) == 2
    assert b'TCP dinle' in komut(c, 'ag tcp dinle')
    bag = TcpEs(es, bytes.fromhex(mac.replace(':', '')))
    bag.yolla(22000, 9001, 914, 0, 2)
    syn = wait_for(p, lambda: tcp[0] if tcp else None)
    assert syn.bayrak == 18
    bag.yolla(22000, 9001, 915, (syn.sira+1) % 2**32, 16)
    once = c.sayi('ag_tcp_rst')
    sayi = olay.count('ack')
    q.call('set_link', {'name': 'nic', 'up': False})
    wait_for(p, lambda: kira() == 0 and c.sayi('ag_tcp_rst') == once+1, seconds=5)
    sonuc = komut(c, 'ag durum')
    assert b'AG DURUM baglantisiz' in sonuc and b'ip 0.0.0.0' in sonuc, sonuc
    assert c.sayi('ag_dns_on_son') == 0
    q.call('set_link', {'name': 'nic', 'up': True})
    wait_for(p, lambda: kira() == 3 and olay.count('ack') > sayi, seconds=12)
    assert b'AG DURUM bagli' in komut(c, 'ag durum')
    cozum()
    assert len(dns) == 3

    # AG18 kısa kesintide yeniden iletimi ölçer. Burada kablo takılmaz.
    assert b'AG AYAR OK' in komut(c, 'ag ayarla 192.0.2.2/24 192.0.2.1')
    tcp.clear()
    bag.yolla(22001, 9001, 1014, 0, 2)
    syn = wait_for(p, lambda: tcp[0] if tcp else None)
    assert (syn.bayrak, syn.onay) == (18, 1015)
    bag.yolla(22001, 9001, 1015, (syn.sira+1) % 2**32, 16)
    once = c.sayi('ag_tcp_rst')
    q.call('set_link', {'name': 'nic', 'up': False})
    wait_for(p, lambda: c.sayi('ag_tcp_rst') == once+1, seconds=5)
    assert b'AG DURUM baglantisiz' in komut(c, 'ag durum')


def canlilik(w, args):
    for model in ('e1000', 'virtio-net-pci'):
        ag_sina(w, args, model, yari_acik)


def yari_acik(c, kira, olay, dns, es, mac, tcp):
    from ag_es import TcpEs
    assert b'TCP sessiz' in komut(c, 'ag tcp sessiz')
    bag = TcpEs(es, bytes.fromhex(mac.replace(':', '')))
    hata, yoklama = c.sayi('ag_tcp_rst'), c.sayi('ag_tcp_yoklama')
    bag.yolla(22000, 9001, 914, 0, 2)
    syn = wait_for(c.p, lambda: tcp[0] if tcp else None)
    assert (syn.bayrak, syn.onay) == (18, 915)
    ack = (syn.sira+1) % 2**32
    bag.yolla(22000, 9001, 915, ack, 16)
    # İkinci yoklamayı yanıtla. Sayaç sıfırlanmalı, kalan üçüne yanıt verme.
    for i in range(1, 6):
        v = wait_for(c.p, lambda: tcp[i] if len(tcp) > i else None, seconds=4)
        assert (v.kaynak_port, v.hedef_port, v.bayrak, v.sira, v.onay) == (9001, 22000, 16, syn.sira, 915)
        assert len(v.yuk) == (v.yuk[12] >> 4)*4
        if i == 2:
            bag.yolla(22000, 9001, 915, ack, 16)
        assert c.sayi('ag_tcp_rst') == hata
    wait_for(c.p, lambda: c.sayi('ag_tcp_rst') == hata+1, seconds=4)
    assert c.sayi('ag_tcp_yoklama') == yoklama+5 and len(tcp) == 6
    assert c.mem(c.symbols['ag_tcp_etkin'], 4) == bytes(4)
    assert b'AG DURUM bagli' in komut(c, 'ag durum')


def hesap(w, args):
    from dalga31_kullanici_kahin import parola_komut
    nvme, sata, _, _ = kurulu(w)
    veri = bolumler(nvme.disk)[3]
    ayar = dict(acilis='nvme', xhci=False, **KAPALI)

    def kayit():
        fat = Fat(veri.read())
        assert isinstance(fat.get('/ada'), dict)
        satir = fat.get('/sistem/kullanicilar')
        assert satir.count(b'\n') == 1 and satir.startswith(b'ada:1000:100:/ev/ada:')
        assert b'yerelbir' not in satir and b'yereliki' not in satir
        return satir.rstrip().split(b':')[-2:]

    with boot(w, nvme, nvme, sata, **ayar) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        assert b'oturum gerekli' in komut(c, 'parola')
        c.expected = c.output()
        parola_komut(c, 'kullanici ekle ada 1000 100', 'yerelbir')
        assert b'HATA' not in komut(c, 'sync')
    once = kayit()
    with boot(w, nvme, nvme, sata, **ayar) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        parola_komut(c, 'giris ada', 'yerelbir', b'GIRIS ada\n')
        c.input('parola')
        for istem, deger in ((b'PAROLA', 'yerelbir'), (b'YENI PAROLA', 'yereliki'),
                             (b'YENI PAROLA TEKRAR', 'yereliki')):
            c.expected += istem + b'\nOKU HAZIR\n'
            wait_for(p, lambda: c.output() == c.expected)
            c.input(deger)
        wait_for(p, lambda: c.output() == c.expected + b'PAROLA DEGISTI\nKABUK_HAZIR\n')
        assert b'yerelbir' not in c.output() and b'yereliki' not in c.output()
        assert b'HATA' not in komut(c, 'sync')
    sonra = kayit()
    assert all(a != b for a, b in zip(once, sonra))
    with boot(w, nvme, nvme, sata, **ayar) as (q, p, s):
        c = acilis_konsolu(w, q, p, s)
        parola_komut(c, 'giris ada', 'yereliki', b'GIRIS ada\n')
        assert b'ada 1000 100' in komut(c, 'kimlik')
        assert b'/ev/ada\n' in komut(c, 'pwd')
    fsck(w, veri, 'hesap')


def gunluk(w, args):
    from acilis_kaydi import icerik
    from dalga47_rapor import imaj_hazirla
    e, esp, nvme, sata = imaj_hazirla(w, 'donus', tani=True)
    once = []
    for no in range(1, 6):
        with boot(e, esp, nvme, sata, **KAPALI) as (q, p, s):
            acilis_konsolu(e, q, p, s)
            assert b'ESP GUNLUK disk dolu' not in s.read_bytes()
        b = icerik(Fat(esp.read()), 'efi/kemgu/gunluk.txt')
        kayitlar = []
        while b:
            baslik, kalan = b.split(b'\n', 1)
            im, sayac, tarih, boy = baslik.split()
            assert im == b'KEMGU' and int(tarih) > 0 and 0 < int(boy) <= min(len(kalan), 9216)
            kayitlar.append((int(sayac), kalan[:int(boy)]))
            b = kalan[int(boy):]
        assert [i for i, _ in kayitlar] == list(range(max(1, no-3), no+1))
        assert kayitlar[:-1] == once[-3:]
        once = kayitlar
    fsck(e, esp, 'donus')
    e, esp, nvme, sata = imaj_hazirla(w, 'dolu', tani=True, esp_doldur=True)
    once = esp.read()
    with boot(e, esp, nvme, sata, **KAPALI) as (q, p, s):
        c = acilis_konsolu(e, q, p, s)
        assert s.read_bytes().count(b'ESP GUNLUK disk dolu') == 1
        assert b'RAM yetmedi' not in s.read_bytes()
        assert komut(c, 'echo hazir') == b'hazir\nKABUK_HAZIR\n'
    assert esp.read() == once
    fsck(e, esp, 'dolu')


ISLER = {f.__name__: f for f in (
    kur, yuva, dogrula, cokme, gozet, dayaniklilik, durum, saat,
    kira, baglanti, canlilik, hesap, gunluk,
)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('isler', nargs='*')
    ap.add_argument('--sure', type=int, default=0)
    args = ap.parse_args()
    if args.sure < 0 or any(ad not in ISLER for ad in args.isler):
        ap.error('Geçersiz süre veya bölüm')
    if not shutil.which('qemu-system-x86_64') or not Path('/usr/share/OVMF/OVMF_CODE_4M.fd').exists():
        print('ATLANDI (QEMU veya OVMF yok)')
        return
    for derleyici in ('build/kemgu', 'build/codegen'):
        with tempfile.TemporaryDirectory(dir='build', prefix='d68-') as dizin:
            kok = Path(dizin).resolve()
            args.derleyici = derleyici
            for ad in dict.fromkeys(args.isler or ISLER):
                # Panik enjekte edilen çekirdeği yalnız çökme sınamasında kullan.
                kip = 'saglamlik' if ad == 'cokme' else ''
                kaynak = kok/(kip or 'normal')
                if not kaynak.exists():
                    kaynak.mkdir()
                    subprocess.run(['bash', 'test/bm_x86_uefi_harness.sh'], check=True, env={
                        **os.environ, 'UEFI_SMP_DENEY': kip,
                        'UEFI_YALNIZ_DERLE': '1', 'UEFI_DERLEYICI': derleyici,
                        'UEFI_CALISMA_DIZINI': str(kaynak),
                        'UEFI_KAYNAK': 'test/ornekler/kem_os_x86_kabuk.kem'})
                w = kok/ad
                w.mkdir()
                for dosya in ('esp', 'k.elf'):
                    (w/dosya).symlink_to(kaynak/dosya)
                ISLER[ad](w, args)
                print('DALGA68', ad, derleyici, 'OK', flush=True)


if __name__ == '__main__':
    main()
