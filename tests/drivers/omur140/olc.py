"""Duran konukta tek ELF'in ve çekirdeğin canlı baytlarını ayrı ölç."""
import argparse
from pathlib import Path
import re
from struct import unpack_from
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from ag104 import (CEKIRDEK, SeriAkis, SurecConsole, boot, cekirdek_derle, imajlar,
                   kabuk_ac, seri_komut)
from arm_kabuk_parite import ISTEM
from bekle import bekle
from dalga42_saglam_kahin import bolge_kullanimi, bos_baytlar
from hizmet111 import baglan, toplu, VERI
from smp_kahin import bellek, semboller
from surec_kahin import kullanici_bellek
from yigin105 import kullanici_okuyucu, tek_is
from hazirla import ADLAR, ISINMA, MASA, bellek_denetle, derle, surec_elf
from sinir import ozet, sinirla


def say(oku, adres):
    return int.from_bytes(oku(adres, 8), 'little')


def yigin(oku, sim):
    bas = sim['__heap_start']
    son = say(oku, sim['kem_bump'])
    assert bas < son <= sim['__heap_end']
    bos = bos_baytlar(oku, bas, son, say(oku, sim['kem_bos']))
    assert 0 <= bos < son-bas
    return son-bas-bos, son-bas


def anlik(w, q, sim, elf, c, pid=None):
    q.call('stop')
    try:
        if c is None:
            def fizik(a, n):
                return bellek(q, w, a, n)
            oku = kullanici_okuyucu(q, w, tek_is(q, w, sim))
            bos = say(fizik, sim['ael_bos'])
        else:
            fizik = c.mem
            tablo = fizik(sim['kdl_dilim_tablo'], 8*272)
            kayit = [unpack_from('<5Q', tablo, i*272+160) for i in range(8)]
            cr3, = (y[4] for y in kayit if y[0] in (1, 2, 5, 7, 8) and (pid is None or y[1] == pid))

            def oku(a, n):
                return kullanici_bellek(c, cr3, a, n)
            bos = c.bos_cerceve()
        canli, tepe = yigin(oku, elf)
        cekirdek, _ = yigin(fizik, sim)
        genel = bolge_kullanimi(oku, elf['kem_global_bolge'])
        etkin = bolge_kullanimi(oku, elf['kem_tah_aktif_R']) if 'kem_tah_aktif_R' in elf else 0
        adet = us = 0
        if 'adet140' in elf:
            adet = say(oku, elf['adet140'])
            if adet:
                hz = say(oku, elf['hz140']) if c is None else 1000*c.sayi('kap_tsc_ms')
                assert hz > 0
                us = round(say(oku, elf['uzun140'])*1e6/hz, 3)
                if adet == ISINMA and 'ilk140' in elf:
                    print('ISINMA_US', round(say(oku, elf['ilk140'])*1e6/hz, 3))
        return canli, -4096*bos, cekirdek, genel, etkin, tepe, adet, us
    finally:
        q.call('cont')


def olc(w, q, p, seri, sim, programlar, baslat, bitir, adet, adim, c=None, *, argumanlar=None, gozlem=None, isinma=ISINMA):
    sonuclar = {}
    for ad, kip, dosya in programlar:
        sunucu = ad == 'sunucu'
        elf = semboller(dosya)
        bos = c.bos_cerceve() if c else say(lambda a, n: bellek(q, w, a, n), sim['ael_bos']) or 3584
        konum = seri.stat().st_size
        arg = {'duzenle': ' /ev/veri/a.txt', 'sunucu': ' http /ev/bin'}.get(ad, '')
        baslat(dosya.stem+(argumanlar or {}).get(ad, arg))

        def kaydet(n):
            if gozlem:
                gozlem(w, q, p, n)
            v = anlik(w, q, sim, elf, c)
            if sunucu:
                # Son isteğin çekirdek tamponu yük altında 20 ms'de kapanmayabilir. İlk örnekle aynı
                # düzeye dönmesini bekle; kalıcı artış dönmez, süre dolunca olduğu gibi kaydedilir.
                taban, son = (veriler[0][3] if veriler else 0), monotonic()+(2 if veriler else .3)
                while v[2] > taban and monotonic() < son:
                    sleep(.05)
                    v = anlik(w, q, sim, elf, c)
            print('ORNEK140', islem, kip, n, *v, flush=True)
            if n >= isinma:
                veriler.append((n-isinma, *v))

        def tus_bekliyor():
            # OLCU111 satırının son baytı henüz kesme içinde olabilir.
            # ARM'de ael_is kaydındaki çağrı numarası (sis_tus_bekle),
            # x86'da tek sürecin KXS_TUS_BEKLIYOR durumunu gözle.
            if c is None:
                r = tek_is(q, w, sim)
                return say(lambda a, n: bellek(q, w, a, n), r+72) == 55
            tablo = c.mem(sim['kdl_dilim_tablo'], 8*272)
            return any(unpack_from('<Q', tablo, i*272+160)[0] == 7 for i in range(8))

        def satir(desen):
            nonlocal konum

            def hazir(b):
                if any(k in b for k in (b'PANIK', b'KABUK_HAZIR', ISTEM)):
                    raise AssertionError((ad, kip, b[-400:]))
                return re.search(desen, b)
            b = bekle(ad, lambda: seri.read_bytes()[konum:], hazir, sure=45, surec=p,
                      bildirim=seri, ilerleme=len)
            m = hazir(b)
            konum += m.end()
            return m

        for islem in MASA if ad == 'masaustu' else (ad,):
            veriler = []
            if sunucu:
                satir(rb'HTTP dinliyor 8080\r?\n')
                with baglan(q, 8080) as sock:
                    for n in range(isinma, isinma+adet+1, adim):
                        toplu(sock, p, b'GET /A.BIN HTTP/1.1\r\nHost: a\r\n\r\n',
                              isinma if n == isinma else adim, VERI)
                        # kaydet, çekirdek tamponunun bırakılmasını kendi yoklar.
                        kaydet(n)
            else:
                for n in (0, *range(isinma, isinma+adet+1, adim)):
                    sayi = int(satir(rb'OLCU111 (\d+)\r?\n')[1])
                    assert sayi == n, ('iş sayacı', islem, n, sayi)
                    bekle('OLCU111 sonrası tuş beklemesi', tus_bekliyor, surec=p)
                    kaydet(sayi)
                    for bas in (True, False):
                        q.call('input-send-event', {'events': [{'type': 'key', 'data': {
                            'down': bas, 'key': {'type': 'qcode', 'data': 'a'}}}]})
                        if bas:
                            sleep(.01)
            sonuclar[islem, kip] = veriler
        if not sunucu:
            bitir()
            sonra = c.bos_cerceve() if c else say(lambda a, n: bellek(q, w, a, n), sim['ael_bos'])
            assert bos == sonra, ('çerçeve iadesi', ad, bos, sonra)
    return sonuclar


def kos(w, arm, adlar, adet, adim, kip, *, ek_veri=None, hazirlayici=None, **olcum):
    programlar = []
    for ad in adlar:
        bugun = ad in surec_elf.TAHLIYELI
        for tah in ([False, True] if kip == 'ikisi' and not bugun else
                    [bugun if kip in ('bugun', 'ikisi') else kip == 'tahliye']):
            if hazirlayici:
                bellek_denetle()
            elf = (hazirlayici or derle)(w, arm, ad, adet, adim, tah)
            programlar.append((ad, 'tahliye' if tah else 'yalin', elf))
    dosya = {d.name: d.read_bytes() for _, _, d in programlar}
    dosya['A.BIN'] = VERI
    veri = {'a.txt': b'ab', **(ek_veri or {})}
    ag = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-:8080',
          '-device', ('virtio-net-device' if arm else 'e1000')+',netdev=n0') if 'sunucu' in adlar else ('-nic', 'none')
    if arm:
        img = Path('build/kem_os.img').resolve()
        sim = semboller(img.with_suffix('.elf'))
        with kabuk_ac(w/'vm', img, True, dosyalar={'bin': dosya, 'veri': veri},
                      ag=ag, ek=('-no-reboot', '-device', 'virtio-keyboard-device')) as (s, q, _):
            def bitir():
                s.bekle(ISTEM)
                s.komut('sonuc', b'0\n')
            return olc(w, q, s.surec, s.seri, sim, programlar,
                       lambda ad: s.yaz(f'baslat {ad}\n'.encode()), bitir, adet, adim, **olcum)
    bellek_denetle()
    cekirdek_derle(w, 'build/codegen', CEKIRDEK)
    usb, nvme, sata = imajlar(w, dosya, dosyalar=veri)
    with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True, ag_aygitlari=ag) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        with ser.open('rb') as f:
            f.seek(0, 2)
            s = SeriAkis(p, f)
            if 'sunucu' in adlar:
                assert b'DHCP OK' in seri_komut(s, 'ag dhcp')

            def bitir():
                b = s.bekle(b'KABUK_HAZIR\n', 15)
                assert b' cikis=0]' in b, b[-400:]
            return olc(w, q, p, ser, c.symbols, programlar, lambda ad: c.input('baslat '+ad),
                       bitir, adet, adim, c, **olcum)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mimari', choices=['aarch64', 'x86_64'])
    ap.add_argument('--kisa', action='store_true')
    ap.add_argument('--kapi', action='store_true')
    ap.add_argument('--dizin', action='store_true', help='İki tahliye eşiğini de aşan dizin deneyi')
    ap.add_argument('--ad', nargs='+', choices=ADLAR, default=ADLAR)
    ap.add_argument('--kip', choices=['ikisi', 'bugun', 'tahliye', 'yalin'], default='ikisi')
    a = ap.parse_args()
    if a.kisa or a.kapi:
        from adres import denetle
        from hazirla import UYG
        denetle(surec_elf.TAHLIYELI, (UYG/'sunucu.kem').read_text(encoding='utf-8'))
    if a.kisa:
        a.ad, a.kip = ['nc', 'sunucu'], 'bugun'
    if a.dizin:
        a.ad = ['dosyalar']
    assert 'sunucu' not in a.ad or a.ad[-1] == 'sunucu'
    with TemporaryDirectory(dir='build', prefix='o140-') as tmp:
        adet, adim = (6000, 300) if a.dizin else (1000, 100)
        veriler = kos(Path(tmp).resolve(), a.mimari == 'aarch64', a.ad, adet, adim, a.kip)

        for (ad, kip), seri in veriler.items():
            if a.kisa or a.kapi or a.dizin:
                sinirla(ad, kip, seri, a.dizin, arm=a.mimari == 'aarch64')
            else:
                ozet(ad, kip, seri, adet, adim)
