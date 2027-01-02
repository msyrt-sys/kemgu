"""H6. Tek açılışta giriş, altı uygulama, ağ, betik ve sürekli pencere çevrimi."""
import argparse
import gorunum139 as gor
from functools import partial
import json
from math import ceil
from pathlib import Path
import re
import shutil
from statistics import median
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from yuk.kabul_egilim import egilim
from ag104 import yerel, VERI, IP
from bekle import bekle
from dalga42_saglam_kahin import anlik_bellek, masa_bellek, semboller
from dalga35_arm_omur_kahin import canli
from masa100 import klavye, TR, KAYNAK, PNG, jpeg, BOZUK
from masa104 import (AYAR, KOMUT, CEKIRDEK, ACILIS, ODAK, Tablet, hucre, derle, cekirdek_derle,
                     kapat, kabuk_ac, EK, ISTEM, imaj, kurulu_imaj, veri_yukle, boot, acilis_konsolu,
                     kayit, yonetici_giris, parola_komut, disk_kur, tikla, Fat, veri_fat)
from masa_eslik import kilit_kontrol
from seri105 import SeriMasa
from tur107 import tur as ps2_turu
from yigin105 import tek_is, acik_fd, kullanici_canli


def arm_olc(c, sim):
    c.hazir()
    q, w = c.q, c.w
    q.call('stop')
    try:
        r = tek_is(q, w, c.sim)
        return canli(q, w, c.sim), kullanici_canli(q, w, r, sim), c.bos(), acik_fd(q, w, r)
    finally:
        q.call('cont')


def x86_olc(c, sim, *, bosta=False):
    def ek():
        adres = c.sayi('omur105_fd')
        assert adres
        # KsvFd.acik, 16 kaydın üç standart akış dışındaki bölümü.
        return (sum(c.mem(adres+i*56+8, 1)[0] != 0 for i in range(3, 16)),)
    if bosta:
        # Yalnız süreçlerin girdi beklemesi yetmez. BSP tahliye sırasında
        # iki bölgeyi birden tutabilir. HLT anındaki örneği karşılaştır.
        from bekle import bekle
        b = bekle('BSP boşta ve tek masaüstü bekliyor',
                  lambda: anlik_bellek(c, sim, bos_cekirdek=True, ek_ornek=ek),
                  sure=15, aralik=.05, surec=c.p)
    else:
        b = masa_bellek(c, sim, ek_ornek=ek)
    return b[6], b[3], b[1], b[7]


def oturum(c, elf, http, sure, aralik, seri=None):
    arm = isinstance(c, Tablet)
    sim = semboller(elf)
    olc = arm_olc if arm else x86_olc
    dokun = Tablet.tikla if arm else tikla
    hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK)
    if arm:
        c.hazir()
    if seri:
        seri.ac()
        c.vurus, c.input = seri.vurus, seri.input
        def dokun(c, x, y):
            seri.tikla(x, y)
    klavye(c)
    c.input('calistir /ev/bin/a.ks')
    hucre(c, *gor.hucre(), 'oturum105', satirlar=8)
    hucre(c, *gor.hucre(), 'Çıkış 0', satirlar=8)
    komut = f'calistir /ev/bin/indir.elf http://{IP}/a.txt /ev/indi.txt'
    if arm:
        from uefi_kabuk_kahin import keys
        for i, ch in enumerate(komut+'\n', 1):
            ad, buyuk = keys(ch)
            c.vurus(ad, *(['shift'] if buyuk else []))
            if i % 8 == 0:
                c.hazir()
    else:
        c.input(komut)
    hucre(c, *gor.hucre(), f'indir tamam {len(VERI)}', satirlar=8, sure=30)
    assert http.istek == [b'GET /a.txt HTTP/1.1'] or (
        len(http.istek) == 1 and http.istek[0].startswith(b'GET /a.txt '))
    print('Betik ve indirme OK')
    def kilit():
        kilit_kontrol(c.vurus, partial(hucre, c))
        c.input('deneme43')
        hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK)

    def tur():
        if not arm and not seri:
            return ps2_turu(c)[0]
        t = monotonic()
        dokun(c, 40, 787)
        hucre(c, 20, 455, 'Terminal', arka=gor.SECIM, on=gor.BEYAZ)
        dokun(c, 45, 463)
        hucre(c, *gor.baslik(2), 'Terminal 2', arka=ODAK)
        c.vurus('f4', 'alt')
        hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK)
        return (monotonic()-t)*1000

    kilit()
    # Son seçim görev yöneticisi. İlk satıra dön ve seçimi koru.
    c.vurus('f1', 'alt')
    for _ in range(6):
        c.vurus('up')
    hucre(c, 20, 455, 'Terminal', arka=gor.SECIM, on=gor.BEYAZ)
    c.vurus('esc')
    hucre(c, *gor.baslik(), 'Terminal 1', arka=ODAK)
    for _ in range(10):
        tur()
    ilk = olc(c, sim)
    print('Başlangıç', ilk)
    assert ilk[3] == 0
    bas = monotonic()
    hedef = min(sure, 60)
    ornekler = []
    veriler = []
    while True:
        veriler.append(tur())
        if monotonic()-bas >= hedef:
            saat = hedef % 3600 == 0 or hedef == sure
            if saat:
                kilit()
            son = olc(c, sim)
            assert ilk[2:] == son[2:], (ilk, son)
            ornekler.append((monotonic()-bas, *son))
            satir = dict(sn=round(monotonic()-bas, 2), cekirdek=son[0], kullanici=son[1],
                         bos_cerceve=son[2], fd=son[3], n=len(veriler), p50_ms=median(veriler),
                         p99_ms=sorted(veriler)[ceil(.99*len(veriler))-1])
            print('Saat' if saat else 'Dakika', json.dumps(satir), flush=True)
            if hedef == sure:
                break
            hedef = min(sure, hedef+60)
            if saat:
                veriler.clear()
        sleep(min(aralik, max(0, hedef-(monotonic()-bas))))

    if len(ornekler) > 62:
        x, *ys = zip(*ornekler[60:])
        for ad, y in zip(('çekirdek', 'kullanıcı', 'çerçeve', 'FD'), ys):
            sonuc = egilim(x, y)
            print(ad, 'saniye başına', sonuc)
            assert abs(sonuc['egim']) <= sonuc['sinir'], (ad, sonuc)
    else:
        print('KISA, eğim kabulü yapılmadı')


def kos(w, d, arm, sure, aralik, seri=False, *, islem=oturum, smp=None, her_tur=False, kurulu=False, kapaninca=None):
    elf = w/'masaustu.elf'
    indir = w/'indir.elf'
    for dosya in (elf, indir):
        derle(d, Path('test/kullanici')/(dosya.stem+'.kem'), dosya, arm=arm)
    veri = {'is': {'asli.bin': KAYNAK, 'dolu.bin': b'dokunma', 'not.txt': ('eski eski '+TR).encode()},
            'foto': {'a.png': PNG[1], 'b.jpeg': jpeg()[0], 'c.png': BOZUK[1]},
            'bin': {'a.ks': b'echo oturum105\n', indir.name: indir.read_bytes()}, 'ayarlar': AYAR}
    if arm:
        veri['bin'][elf.name] = elf.read_bytes()
        disk = disk_kur(w, veri, yonetici=True)
    else:
        # Yalnız ölçüm imajında geçerli FD tablosunun adresini dışarı ver.
        kaynak = w/CEKIRDEK.name
        s = CEKIRDEK.read_text(encoding='utf-8')
        if her_tur:
            # Yalnız konukta kabuk döngüsünü sık tahliyeyle sına.
            kur = 'ks_sanal_etkin=0; }'
            assert s.count(kur) == 1
            s = s.replace(kur, 'kem_tahliye_esik_ayarla(0); '+kur)
        nokta = 'kxs_cikis_eslendi=dizi_al(b.fds,1).acik;'
        assert s.count(nokta) == 1
        sonda = """
küresel değişken omur105_fd: tam64=0;
çıplak işlev omur105_yaz(adres: tam64) {
    değişken p: *tam64=(&omur105_fd) olarak *tam64;
    omur105_fd=adres;
    güvensiz { satıriçi_asm {
        mimari:x86_64
        şablon:r#"nop"#
        girdi("r",p) bozulan("~{memory}")
    } }
}
"""
        kaynak.write_text(s.replace(nokta, nokta+' omur105_yaz(ksv_fd_deposu(b.fds));')+sonda,
                          encoding='utf-8')
        cekirdek_derle(w, d, kaynak)
        nvme, bolum = kurulu_imaj(w, masaustu=elf.read_bytes() if seri or kurulu else None)
        sata = imaj(w, 'kucuk.img', 32*2048)
        veri['sistem'] = {'kullanicilar': kayit('yon', 0, 0, 'deneme43')}
        veri[''] = {elf.name: elf.read_bytes()}
        veri_yukle(w, bolum, veri)
    with yerel(True) as http:
        yon = f'user,id=n0,restrict=on,guestfwd=tcp:{IP}:80-cmd:nc -N 127.0.0.1 {http.server_address[1]}'
        aygit = 'virtio-net-device' if arm else 'e1000'
        ag = ('-netdev', yon, '-device', aygit+',netdev=n0')
        if arm:
            img = Path('build/kem_os.img').resolve()
            ek = ('-smp', str(smp)) if smp else ()
            with kabuk_ac(w/'vm', img, True, disk=disk, ek=(*EK, '-no-reboot', *ek), ag=ag) as (s, q, _):
                c = Tablet(w, s, q, img)
                yonetici_giris(s)
                islem(c, elf, http, sure, aralik)
                c.vurus('esc')
                s.bekle(ISTEM)
                s.komut('sonuc', b'0\n')
                assert c.bos() == 3584
                if kapaninca:
                    kapaninca(c, elf, http, s)
            fat = veri_fat(disk)
        else:
            ayar = {**ACILIS, 'ag_aygitlari': ag}
            if smp:
                ayar['smp'] = smp
            with boot(w, nvme, nvme, sata, **ayar,
                      gop_coz=(1280, 800), seri_stdio=seri) as (q, p, ser):
                c = acilis_konsolu(w, q, p, ser)
                # Adres açılıştan bir saniye kadar sonra gelir. Hemen indiren program -101 alır.
                bekle('DHCP adresi', lambda: int.from_bytes(c.mem(int.from_bytes(c.mem(c.symbols['ag_l3_alan'], 8), 'little')+8, 8), 'little'),
                      bool, sure=30, surec=p)
                if seri:
                    with ser.open('rb') as akis:
                        akis.seek(0, 2)
                        uart = SeriMasa(p, akis)
                        # Giriş paneli yerel klavye gerektirir. Oturumda yalnız UART kullan.
                        c.input('giris yon')
                        uart.bekle(b'OKU HAZIR\n', 20)
                        c.input('deneme43')
                        uart.bekle(b'GIRIS yon\n', 20)
                        uart.bekle(b'KABUK_HAZIR\n', 20)
                        from dalga53_ilk_acilis import sihirbazi_gec
                        sihirbazi_gec(c)
                        islem(c, elf, http, sure, aralik, uart)
                        uart.kapat()
                else:
                    parola_komut(c, 'giris yon', 'deneme43', b'GIRIS yon\n')
                    konum = len(c.output())
                    if kurulu:
                        from dalga53_ilk_acilis import sihirbazi_gec
                        sihirbazi_gec(c)
                    else:
                        c.input(KOMUT)
                    islem(c, elf, http, sure, aralik)
                    if kurulu:
                        from dalga12_kahin import wait_for
                        c.vurus('esc')
                        wait_for(p, lambda: b'cikis=0]\nKABUK_HAZIR\n' in c.output()[konum:])
                        # Kurulu masaüstü dört bölgenin özetini ve kendi PID'sini
                        # duyurur. S5 öncesi bu ek çıktının tamamını doğrula.
                        oturum_ciktisi = c.output()
                        desen = rb'MASAUSTU HAZIR 1280x800\n'
                        for ad in (b'duvar', b'cubuk', b'baslik', b'icerik'):
                            desen += rb'EKRAN OZET '+ad+rb'(?: [0-9]+){4} [0-9a-f]{64}\n'
                        desen += rb'\[MASAUSTU\.ELF pid=[1-9][0-9]* cikis=0\]\nKABUK_HAZIR\n'
                        assert oturum_ciktisi[:konum] == c.expected and re.fullmatch(desen, oturum_ciktisi[konum:]), oturum_ciktisi[-768:]
                        c.expected = oturum_ciktisi
                    else:
                        kapat(c, konum)
                        if kapaninca:
                            kapaninca(c, elf, http, None)
                    c.shutdown()
            fat = Fat(bolum.read())
    fat.verify_info()
    assert fat.get('/indi.txt') == VERI


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('mimari', choices=['aarch64', 'x86_64'])
    p.add_argument('--sure', type=int, default=7200)
    p.add_argument('--aralik', type=float, default=15)
    p.add_argument('--girdi', choices=['qmp', 'seri'], default='qmp')
    a = p.parse_args()
    if a.mimari != 'x86_64' and a.girdi == 'seri':
        p.error('Yerel seri masa kayıt protokolü x86_64 içindir')
    if a.sure < 1 or a.aralik < 0:
        p.error('Süre pozitif ve aralık negatif olmayan bir sayı olmalı')
    if not shutil.which('qemu-system-'+a.mimari) or not shutil.which('nc'):
        print('ATLANDI (QEMU veya nc yok): omur105')
    else:
        with TemporaryDirectory(dir='build', prefix='o105-') as td:
            try:
                kos(Path(td).resolve(), a.derleyici, a.mimari == 'aarch64', a.sure, a.aralik, a.girdi == 'seri')
            except Exception:
                son = Path(td)/'uygulama-hucre.ppm'
                if son.exists():
                    shutil.copyfile(son, Path('build')/('omur105-'+a.mimari+'.ppm'))
                raise
