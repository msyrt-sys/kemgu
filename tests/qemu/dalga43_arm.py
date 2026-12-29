"""ARM64 RAMFB ayar, oturum, çöp kutusu ve sayaç kâhini."""

import gorunum139
import argparse
from pathlib import Path
import ramfb_eski
import struct
import subprocess
import zlib

from ag_arm_derle import derle
from arm_kabuk_parite import ISTEM
from masa_ozet import arm_hazir
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga12_fat import Fat
from dalga42_masaustu_kahin import duvar_ornekleri
from psf_kahin import font_yukle, glif_ciz, gri_metin, screendump


EK = ('-device', 'virtio-tablet-device', '-device', 'virtio-keyboard-device',
      '-rtc', 'base=2026-12-14T10:00:00')
AG = ('-netdev', 'user,id=a,restrict=on', '-device', 'virtio-net-device,netdev=a')


def olay(q, tur, veri):
    q.call('input-send-event', {'events': [{'type': tur, 'data': veri}]})


def tus(q, ad, *degistiriciler):
    for bas, liste in ((True, (*degistiriciler, ad)), (False, (ad, *reversed(degistiriciler)))):
        for k in liste:
            olay(q, 'key', {'down': bas, 'key': {'type': 'qcode', 'data': k}})


def yaz(q, s, yazildi):
    ozel = {'+': ('equal', 'shift'), ':': ('semicolon', 'shift'), ' ': ('spc',), '.': ('dot',), '/': ('slash',)}
    for i, k in enumerate(s):
        tus(q, *ozel.get(k, (k,)))
        yazildi(s[:i+1])
    tus(q, 'ret')


def git(q, x, y, gen, yuk):
    q.call('input-send-event', {'events': [
        {'type': 'abs', 'data': {'axis': eksen, 'value': round(p * 32767 / (boy-1))}}
        for eksen, p, boy in (('x', x, gen), ('y', y, yuk))
    ]})


def sol(q, bas):
    olay(q, 'btn', {'button': 'left', 'down': bas})


def tikla(q, x, y, gen, yuk):
    git(q, x, y, gen, yuk)
    sol(q, True)
    sol(q, False)
    git(q, gen-24, 64, gen, yuk)


def piksel_kahini(w, c, q):
    font = font_yukle()
    ekran = w / 'arm43.ppm'

    def goruntu():
        return screendump(q.f, ekran, q.response)

    def hucre(x, y, metin, *, on=gorunum139.ON, arka=gorunum139.IC, olcek=1, gri=False):
        g = len(metin) * 8
        buf = [arka] * (g * 16)
        for i, harf in enumerate(metin):
            glif_ciz(buf, g, 16, font, i*8, 0, ord(harf), on, arka)
        beklenen = b''.join(buf[j//olcek*g+i//olcek].to_bytes(3, 'big')
                             for j in range(16*olcek) for i in range(g*olcek))
        if gri:
            assert olcek == 2
            beklenen = gri_metin(metin, on, arka)

        def oku():
            gen, yuk, b = goruntu()
            if x+g*olcek > gen or y+16*olcek > yuk:
                return gen, yuk
            gercek = b''.join(b[(i*gen+x)*3:(i*gen+x+g*olcek)*3] for i in range(y, y+16*olcek))
            if gercek == beklenen:
                return True
            i = next(i for i in range(len(gercek)//3) if gercek[i*3:i*3+3] != beklenen[i*3:i*3+3])
            return x+i%(g*olcek), y+i//(g*olcek), gercek[i*3:i*3+3].hex(), beklenen[i*3:i*3+3].hex()

        bekle(f'RAMFB hücre {metin!r} ({x}, {y})', oku, lambda b: b is True, surec=c.surec)
        return ekran

    return goruntu, hucre


def bellek(w, q, p, n):
    yol = w/'arm43-olcum.bin'
    q.call('human-monitor-command', {'command-line': f'pmemsave {p:#x} {n} "{yol}"'})
    return yol.read_bytes()


def veri_fat(disk):
    with disk.open('rb') as f:
        # İkinci GPT girdisi veri bölümüdür.
        f.seek(2*512+128+32)
        ilk, son = struct.unpack('<QQ', f.read(16))
        f.seek(ilk*512)
        return Fat(f.read((son-ilk+1)*512))


def kos(w, imaj, ornek, profil):
    (_, png, renk), *_ = duvar_ornekleri()
    dosyalar = {'ayarlar': {'sistem.cfg': b'ekran=1024x768\n', 'duvar.png': png},
                'belgeler': {'not.txt': b'ARM64 kalici not\n'}}
    if profil:
        nm = subprocess.check_output(['llvm-nm', imaj.with_suffix('.elf')], text=True)
        p = next(int(s.split()[0], 16) for s in nm.splitlines() if s.endswith(' arf_masa_profili'))
    with kabuk_ac(w/'ilk', imaj, True, dosyalar=dosyalar, ek=EK, ag=AG) as (c, q, _):
        goruntu, hucre = piksel_kahini(w, c, q)
        c.yaz(b'baslat masaustu ayarlar\n')
        arm_hazir(c)
        hucre(104, 92, 'Yazı 1', arka=gorunum139.PANEL)
        pencere_x, pencere_y = 96, 64
        for kod, gen, yuk in (('1280x800', 1280, 800), ('1920x1080', 1920, 1080),
                              ('640x400', 640, 400), ('1024x768', 1024, 768)):
            g, h, _ = goruntu()
            tikla(q, pencere_x+16, pencere_y+28+7*16+5, g, h)
            bekle(f'RAMFB {kod}', goruntu, lambda p: p[:2] == (gen, yuk), surec=c.surec)
            pencere_x = min(pencere_x, gen-560)
            pencere_y = min(pencere_y, yuk-24-344)
            hucre(pencere_x+8, pencere_y+28+7*16, f'RAMFB {kod}', arka=gorunum139.PANEL)

        gen, yuk, _ = goruntu()
        x, y = pencere_x+8, pencere_y+28
        tikla(q, x+12, y+21, gen, yuk)
        hucre(x, y+16, 'Karşıt tema', on=gorunum139.BEYAZ, arka=0x0648b0)
        tikla(q, x+12, y+21, gen, yuk)
        hucre(x, y+16, 'Açık tema', on=0x101820, arka=0x9dc3e9)
        tikla(q, x+12, y+5, gen, yuk)
        hucre(x, y, 'Yazı 2', on=0x101820, arka=0x9dc3e9, olcek=2)
        tikla(q, x+12, y+5, gen, yuk)
        hucre(x, y, 'Yazı 1', on=0x101820, arka=0x9dc3e9)
        tikla(q, x+12, y+51, gen, yuk)
        hucre(x, y+48, 'Klavye US', on=0x101820, arka=0x9dc3e9)
        def ayar_girdi(metin):
            hucre(x, y+128, metin, on=0x101820, arka=0x9dc3e9)

        tikla(q, x+12, y+67, gen, yuk)
        yaz(q, '+03:00', ayar_girdi)
        hucre(x, y+64, 'UTC farkı (dk) 180', on=0x101820, arka=0x9dc3e9)
        hucre(gen-56, yuk-20, '13:00', on=0x101820, arka=0xd5e0e9)
        tikla(q, x+12, y+84, gen, yuk)
        yaz(q, '10.0.2.42/33 10.0.2.2 10.0.2.3', ayar_girdi)
        hucre(x, y+128, 'Geçersiz ayar', on=0x101820, arka=0xf2f5f8)
        hucre(x, y+80, 'Ağ DHCP', on=0x101820, arka=0x9dc3e9)
        tikla(q, x+12, y+84, gen, yuk)
        yaz(q, '10.0.2.42/24 10.0.2.2 10.0.2.3 10.0.2.4', ayar_girdi)
        ekran = hucre(x, y+80, 'Ağ Sabit IPv4', on=0x101820, arka=0x9dc3e9)
        if ornek:
            ornek.with_suffix('.ag.ppm').write_bytes(ekran.read_bytes())
        tikla(q, x+12, y+37, gen, yuk)
        yaz(q, '/ayarlar/duvar.png', ayar_girdi)
        hucre(x, y+32, 'Duvar /ayarlar/duvar.png', on=0x101820, arka=0x9dc3e9)
        bekle('RAMFB PNG zemin', goruntu, lambda im:
              im[2][(500*gen+820)*3:(500*gen+820)*3+3] == renk[500*3//(yuk-24)][820*4//gen],
              surec=c.surec)

        tikla(q, 72, 110, gen, yuk)
        tus(q, 'l', 'ctrl')
        yaz(q, '/ev/belgeler', lambda s: hucre(72, 92, s, on=0x101820, arka=0xf2f5f8))
        hucre(72, 92, '/ev/belgeler', on=0x101820, arka=0xf2f5f8)
        git(q, 77, 74, gen, yuk)
        sol(q, True)
        git(q, 117, 94, gen, yuk)
        sol(q, False)
        hucre(112, 112, '/ev/belgeler', on=0x101820, arka=0xf2f5f8)
        if profil:
            adres, = struct.unpack('<Q', bellek(w, q, p, 8))
            sayaclar = bekle('RAMFB sürükleme sayaçları',
                             lambda: struct.unpack('<6Q', bellek(w, q, adres, 48)),
                             lambda s: all(s[:4]) and s[4] < s[5], surec=c.surec)
            print('DALGA43 ARM PROFIL', *sayaclar, flush=True)
        tikla(q, gen-142, yuk-11, gen, yuk)
        hucre(120, 100, '/ev', on=0x101820, arka=0xf2f5f8)
        # Dosya listesinin sırası konuk FAT sırasıdır; ad eşleşmesine göre satır seçilir.
        y = next(y for y in range(132, 245, 16)
                 if satir_var(w, c, q, 120, y, 'BELGELER/', gen))
        tikla(q, 130, y+3, gen, yuk)
        # Tablet ve klavye ayrı virtio kuyruklarında. Enter'dan önce
        # konuğun tıklamayı işleyip doğru satırı seçtiğini ekrandan doğrula.
        hucre(120, y, 'BELGELER/', on=0x101820, arka=0x9dc3e9)
        tus(q, 'ret')
        hucre(120, 100, '/ev/BELGELER', on=0x101820, arka=0xf2f5f8)
        tus(q, 'delete')
        hucre(120, 116, 'Çöpe taşı? Enter/Esc', on=0x101820, arka=0xf2f5f8)
        tus(q, 'ret')
        tus(q, 'f7')
        hucre(120, 100, 'Çöp kutusu', on=0x101820, arka=0xf2f5f8)
        hucre(120, 132, '/ev/BELGELER/not.txt', on=0x101820, arka=0x9dc3e9)
        tus(q, 'f8')
        hucre(120, 116, 'Geri alındı', on=0x101820, arka=0xf2f5f8)
        tus(q, 'f7')
        hucre(120, 132, 'not.txt', on=0x101820, arka=0x9dc3e9)
        if ornek:
            # Belge örneğini RAMFB aynı kareyi iki kez verdikten sonra al.
            once = None
            def durgun():
                nonlocal once
                simdi = goruntu()
                esit = simdi == once
                once = simdi
                return esit

            bekle('RAMFB belge karesi', durgun, surec=c.surec)
            ornek.write_bytes((w/'arm43.ppm').read_bytes())
        tus(q, 'esc')
        c.bekle(ISTEM)

    disk = w/'ilk'/'disk.img'
    fat = veri_fat(disk)
    assert fat.get('/BELGELER/not.txt') == b'ARM64 kalici not\n'
    ayar = fat.get('/AYARLAR/sistem.cfg')
    assert all(s in ayar for s in (b'ekran=1024x768\n', b'klavye=us\n', b'saat_dilimi=+03:00\n',
                                  b'ag=sabit\n', b'adres=10.0.2.42/24\n', b'dns2=10.0.2.4\n')), ayar
    erisim = fat.get('/AYARLAR/erisim')
    assert erisim == b'13\n/ayarlar/duvar.png', erisim
    kayit = fat.get('/AYARLAR/masa.dat')
    assert zlib.crc32(kayit[:-8]) == struct.unpack_from('<Q', kayit, len(kayit)-8)[0]
    adet = struct.unpack_from('<Q', kayit, 8)[0]
    yer = next(i for i in range(adet) if kayit[24+1080*i+56:24+1080*i+68] == b'/ev/belgeler')
    assert struct.unpack_from('<5Q', kayit, 24+1080*yer) == (1, 104, 84, 272, 160)
    with kabuk_ac(w/'yeniden', imaj, True, disk=disk, ek=EK, ag=AG) as (c, q, _):
        goruntu, hucre = piksel_kahini(w, c, q)
        c.yaz(b'baslat masaustu oturum\n')
        arm_hazir(c)
        bekle('RAMFB kayıtlı çözünürlük', goruntu, lambda p: p[:2] == (1024, 768), surec=c.surec)
        tikla(q, 72+128*yer, 758, 1024, 768)
        hucre(112, 112, '/ev/belgeler', on=0x101820, arka=0xf2f5f8)
        c.yaz(b'q')
        c.bekle(ISTEM)
        c.komut('ag durum', b'DHCP 0 ip 10.0.2.42 dns 10.0.2.3 dns2 10.0.2.4\n')
    bozuk = bytearray(kayit)
    bozuk[32] ^= 1
    bozuk_ayarlar = {'sistem.cfg': ayar, 'erisim': erisim, 'duvar.png': png, 'masa.dat': bytes(bozuk)}
    with kabuk_ac(w/'bozuk', imaj, True, dosyalar={'ayarlar': bozuk_ayarlar}, ek=EK, ag=AG) as (c, q, _):
        _, hucre = piksel_kahini(w, c, q)
        c.yaz(b'baslat masaustu oturum\n')
        arm_hazir(c)
        hucre(72, 92, '/', on=0x101820, arka=0xf2f5f8)
        c.yaz(b'q')
        c.bekle(ISTEM)
    print('DALGA43 ARM OK RAMFB, ayarlar, kipler, canlı oturum, CRC ve geri alınan dosya', flush=True)


def turkce_kos(w, imaj, ornek):
    dosyalar = {'ayarlar': {'sistem.cfg': b'ekran=1024x768\nklavye=tr-q\n', 'erisim': b'20\n'}}
    kodlar = ('dot', 'bracket_left', 'i', 'apostrophe', 'comma', 'semicolon', 'bracket_right')
    harfler = 'çğıiöşüÇĞIİÖŞÜ'

    def terminal(q):
        tikla(q, 74, 103, 1024, 768)
        tus(q, 'l', 'ctrl')

    def f_yaz(q, hucre):
        for i, kod in enumerate(('h', 'a', 'm', 'a', 'k', 'spc', 's', 'r')):
            tus(q, kod)
            hucre(72, 92, 'tusum iı'[:i+1], olcek=2, gri=True)
        tus(q, 'q', 'alt_r')

    with kabuk_ac(w/'ilk', imaj, True, dosyalar=dosyalar, ek=EK) as (c, q, _):
        _, hucre = piksel_kahini(w, c, q)
        c.yaz(b'baslat masaustu ayarlar\n')
        arm_hazir(c)
        hucre(104, 92, 'Yazı 2', arka=gorunum139.PANEL, olcek=2)
        hucre(104, 188, 'Klavye Türkçe Q', olcek=2)
        terminal(q)
        def harfleri_yaz(gri):
            # VirtIO kuyruğuna yeni tuşu ancak bir önceki glif çizilince bırak.
            for i, kod in enumerate(kodlar * 2):
                tus(q, kod, *(('shift',) if i >= len(kodlar) else ()))
                hucre(72, 92, harfler[:i+1], olcek=2, gri=gri)

        harfleri_yaz(False)
        tus(q, 'esc')
        tus(q, 'f1')
        tus(q, 'f9')
        hucre(104, 92, 'Yazı 2 gri F9', arka=gorunum139.PANEL, olcek=2, gri=True)
        terminal(q)
        harfleri_yaz(True)
        yol = hucre(72, 92, harfler, olcek=2, gri=True)
        if ornek:
            ornek.write_bytes(yol.read_bytes())
        tus(q, 'esc')
        tus(q, 'f1')
        tus(q, 'f9')
        hucre(104, 92, 'Yazı 2 ', arka=gorunum139.PANEL, olcek=2)
        tus(q, 'f9')
        hucre(104, 92, 'Yazı 2 gri F9', arka=gorunum139.PANEL, olcek=2, gri=True)
        tus(q, 'spc', 'ctrl', 'alt')
        hucre(104, 188, 'Klavye US', olcek=2, gri=True)
        tus(q, 'spc', 'ctrl', 'alt')
        hucre(104, 188, 'Klavye Türkçe F', olcek=2, gri=True)
        terminal(q)
        f_yaz(q, hucre)
        hucre(72, 92, 'tusum iı@', olcek=2, gri=True)
        c.yaz(b'q')
        c.bekle(ISTEM)

    disk = w/'ilk'/'disk.img'
    fat = veri_fat(disk)
    assert b'klavye=tr-f\n' in fat.get('/AYARLAR/sistem.cfg')
    assert fat.get('/AYARLAR/erisim') == b'28\n'
    with kabuk_ac(w/'yeniden', imaj, True, disk=disk, ek=EK) as (c, q, _):
        _, hucre = piksel_kahini(w, c, q)
        c.yaz(b'baslat masaustu ayarlar\n')
        arm_hazir(c)
        hucre(104, 188, 'Klavye Türkçe F', olcek=2, gri=True)
        terminal(q)
        f_yaz(q, hucre)
        hucre(72, 92, 'tusum iı@', olcek=2, gri=True)
        c.yaz(b'q')
        c.bekle(ISTEM)
    print('DALGA45 ARM OK Türkçe Q/F, AltGr, 14 normal ve gri glif, FAT kaydı ve yeniden açılış', flush=True)


def satir_var(w, c, q, x, y, metin, gen):
    g = len(metin)*8
    buf = [0xf2f5f8] * (g*16)
    font = font_yukle()
    for i, h in enumerate(metin):
        glif_ciz(buf, g, 16, font, i*8, 0, ord(h), 0x101820, 0xf2f5f8)
    beklenen = b''.join(v.to_bytes(3, 'big') for v in buf)
    _, _, b = screendump(q.f, w/'arm43-liste.ppm', q.response)
    return beklenen == b''.join(b[(j*gen+x)*3:(j*gen+x+g)*3] for j in range(y, y+16))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici', type=Path)
    p.add_argument('--kaynak', type=Path, default=Path('build/kem_os_comb.kem'))
    p.add_argument('--ornek', type=Path)
    p.add_argument('--profil', action='store_true')
    p.add_argument('--turkce', action='store_true')
    a = p.parse_args()
    w = a.calisma.resolve()
    kaynak = ramfb_eski.yaz(w, a.kaynak)
    if a.profil:
        once = 'sabit ARF_MASA_PROFIL: mantıksal=yanlış;'
        s = kaynak.read_text(encoding='utf-8')
        assert s.count(once) == 1
        kaynak = w/'profil.kem'
        kaynak.write_text(s.replace(once, once.replace('yanlış', 'doğru')), encoding='utf-8')
    imaj = derle(w/'cekirdek', a.derleyici, kaynak)
    if a.turkce:
        turkce_kos(w, imaj, a.ornek)
    else:
        kos(w, imaj, a.ornek, a.profil)
