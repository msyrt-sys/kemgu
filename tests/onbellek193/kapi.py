"""Gerçek FAT32 diski, EL0 çağrıları, QMP bellek ve d0 sayaçları."""
from collections import Counter
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
from time import monotonic

from bekle import bekle
from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from dalga12_imaj import DATA, ESP, gpt
from surec_imaj import dosyali_fat
from arm_ramfb_kahin import kabuk_ac
import boz
import ram
from kapali import kapat, simge
from olc import AG, girdi
from smp_kahin import bellek, sayac
from surec_elf import derle
from yas115 import Sayac

D = Path(__file__).parent
IMAJ = Path('build/kem_os.img')


def io(q):
    d, = [x['stats'] for x in q.call('query-blockstats') if x.get('device') == 'd0']
    return Counter({k: d[k] for k in ('rd_operations', 'rd_bytes', 'wr_operations', 'flush_operations')})


def hazirla(w):
    hedef = w/'dene.elf'
    kaynak = w/'dene.kem'
    kaynak.write_bytes((D/'deney.kem.in').read_bytes())
    derle('build/codegen', kaynak, hedef, arm=True)
    veri = girdi()
    veri['veri']['c'] = veri['veri']['b']
    return {'bin': {'dene.elf': hedef.read_bytes()}, **veri}


def dene(w, imaj, dosyalar, cpu, acik):
    say = Sayac(w, imaj.with_suffix('.elf'))
    with kabuk_ac(w/'q', imaj, dosyalar=dosyalar, ek=('-no-reboot', '-smp', str(cpu), *say.ek),
                  ag=AG, aygit=True) as (c, q, ms):
        assert len(q.call('query-cpus-fast')) == cpu
        h = sayac(q, w, simge(imaj, 'afd_onbellek'))
        print('CPU', cpu, 'ilk istem ms', ms, 'havuz', hex(h))
        assert bool(h) == acik

        def durum():
            if not h:
                return (0,)*5
            assert sayac(q, w, h) == 320
            return struct.unpack('<5Q', bellek(q, w, h+64, 40))

        isler = simge(imaj, 'ael_isler')
        iz = []

        def kos(ad, beklenen=None):
            # ELF yüklemesi ve onun FAT sektörleri sayımın dışında.
            c.yaz(('baslat dene '+ad+'\n').encode())
            c.bekle(b'HAZIR193\n')
            # HAZIR193 sonrasında ELF tek başına bir bayt bekliyor.
            tablo = sayac(q, w, isler)
            r, = [x for x in struct.unpack('<8Q', bellek(q, w, tablo, 64)) if x]
            pid = sayac(q, w, r+64)
            cekirdek = sayac(q, w, sayac(q, w, r+144)+96)-1
            iz.append((pid, cekirdek))
            # ELF de havuzu kullanır. İsabeti diskle aynı pencerede say.
            bas = durum()[1]
            once = say.oku()
            ilk = io(q)
            c.yaz(b'x')
            b = c.bekle(b'kemgu> ', sure=20)
            fark = io(q)-ilk
            komut = sum(say.fark(once).values())
            kod = c.komut('sonuc')
            print(ad, kod.strip(), komut, dict(fark), durum(), flush=True)
            assert kod == b'0\n' and b == b'kemgu> ', (ad, kod, b)
            if beklenen is not None:
                assert durum()[1]-bas == beklenen
            return fark

        # Boş işin ölçüm penceresinde hiç istek olmamalı.
        kos('bos')
        taban = kos('bos')
        assert not taban
        for ad, adet in [('kucuk', 1), ('buyuk', 256), ('dizin', 1)]:
            ilk = kos(ad)
            son = kos(ad, adet if acik else None)
            assert ilk['rd_operations'] > taban['rd_operations']
            if acik:
                assert son == taban, (ad, son, taban)
            elif ad != 'dizin':
                assert son['rd_bytes'] >= adet*4096
            else:
                # Eski 128 sektör de üç dizin sektörünü barındırabilir.
                assert durum() == (0,)*5 and son['rd_bytes'] <= ilk['rd_bytes']
        if not acik:
            return
        print('PID ve son EL0 işlemcisi', iz)
        assert len(set(p for p, _ in iz)) == len(iz)
        assert {c for _, c in iz} == set(range(cpu))
        # Tek CPU'da sıcak yol kullanıldı mı? AP'ler doğrudan erişemez.
        hizli = sayac(q, w, h+104)
        assert (hizli >= 65 if cpu == 1 else hizli == 0), (cpu, hizli)
        print('Kısa yoldan okuma', hizli)
        # İki 256 sayfalık dosya 320 yuvaya birlikte sığmaz.
        once = durum()[3]
        kos('fazla')
        assert durum()[3]-once >= 192
        assert not kos('fazla')
        assert kos('buyuk')['rd_bytes'] >= 192*4096
        assert not kos('buyuk')
        assert sayac(q, w, simge(imaj, 'afd_onbellek')) == h
        # Yeni yazım tüm eski adları düşürür. Bir sonraki kısa okuma soğuk.
        for ad in ('ilk', 'yaz', 'kes', 'tasi', 'sil'):
            fark = kos(ad)
            assert fark['wr_operations'] and fark['flush_operations']
        kos('sinir')
        # Aygıtın kapasite bildirimi aynı yolun isabetini düşürmelidir.
        kos('kucuk')
        assert not kos('kucuk')
        boy = (w/'q'/'disk.img').stat().st_size
        q.call('block_resize', {'device': 'd0', 'size': boy+4096})
        assert kos('kucuk')['rd_bytes'] >= 4096
        q.call('block_resize', {'device': 'd0', 'size': boy})
        ad, sayfa, yok, atma, on = durum()
        assert ad>0 and sayfa>=258 and yok>0 and on>0
        print('isabet', sayfa, 'ad', ad, 'yok', yok, 'atma', atma, 'önden', on)
        # ayir kabuğu kapatır. Sonraki bağ için eski adların nesli geçersiz.
        bagli = simge(imaj, 'av_bagli_disk')
        surum = simge(imaj, 'kd_icerik_surumu')
        eski = sayac(q, w, surum)
        assert sayac(q, w, bagli) and sayac(q, w, h+16) == eski
        c.yaz(b'ayir\n')
        bekle('disk ayrıldı', lambda: sayac(q, w, bagli), lambda a: a == 0, surec=c.surec)
        assert sayac(q, w, surum) != eski
        print('Bağ ayrıldı, nesil yenilendi')
    disk = w/'q'/'disk.img'
    _, lba, _ = host_liste(disk)[1]
    fat = host_fat(disk, lba)
    adlar = {a.lower(): a for a in fat.directory(fat.root)}
    assert 'bir' not in adlar and fat.get(adlar['iki']) == b'D'


def yazma_hatasi(w, dosyalar):
    esp, veri, disk = (w/ad for ad in ('esp.fat', 'veri.fat', 'hata.img'))
    dosyali_fat(esp, {})
    dosyali_fat(veri, {'bin': dosyalar['bin'], '': {'bir': b'A'}})
    gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
    _, lba, _ = host_liste(disk)[1]
    kural = w/'yaz.conf'
    kural.write_text('[inject-error]\nevent = "none"\niotype = "write"\nerrno = "5"\n'
                     f'sector = "{lba}"\n', encoding='ascii')
    with kabuk_ac(w/'hata', IMAJ, disk=f'blkdebug:{kural}:{disk}', ek=('-no-reboot',)) as (c, q, _):
        c.yaz(b'baslat dene hata\n')
        c.bekle(b'HAZIR193\n')
        c.yaz(b'x')
        c.bekle(b'kemgu> ')
        c.komut('sonuc', b'0\n')
        d, = [x['stats'] for x in q.call('query-blockstats') if x.get('device') == 'd0']
        assert d['failed_wr_operations'] > 0, d
        print('EIO', d['failed_wr_operations'])
    fat = host_fat(disk, lba)
    ad, = [a for a in fat.directory(fat.root) if a.lower() == 'bir']
    assert fat.get(ad) == b'A'


def main():
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    os.environ['KEMGU_ARM_HIZ'] = 'tcg'
    bas = monotonic()
    boz.dene()
    ram.dene()
    with TemporaryDirectory(dir='build', prefix='ob193-') as td:
        w = Path(td).resolve()
        dosyalar = hazirla(w)
        for cpu in (1, 2):
            d = w/str(cpu)
            d.mkdir()
            dene(d, IMAJ, dosyalar, cpu, True)
        yazma_hatasi(w, dosyalar)
        d = w/'kapali'
        d.mkdir()
        dene(d, kapat(d, IMAJ), dosyalar, 1, False)
    print('ONBELLEK193 OK', round(monotonic()-bas, 2), 'sn')


if __name__ == '__main__':
    main()
