"""QMP quit ile FAT32 ESP ve ext2 işlemlerinin yazma sınırlarını ölçer."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from dataclasses import replace
from pathlib import Path
from random import Random
import os
import re
from struct import unpack_from
import subprocess
from time import monotonic

from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, FAT_LEN, gpt
from dalga12_kahin import boot, wait_for
from ext2_yaz_kahin import LINUX
from ext2_meta_kahin import imaj_yap
from fat_yazici import seyrek_yaz
from surec_imaj import imajlar
from tani_esp import tani_esp


KOK = Path(__file__).resolve().parents[3]
KAYNAK = KOK / 'test/ornekler/kem_os_x86_kabuk.kem'
KALIP = Path(__file__).with_name('dalga49_kesinti_konuk.kem.in')
FAT_YOL = '/EFI/KEMGU/PANIK.TXT'
EXT_YOL = '/alt/eski.txt'
FAT_ESKI = bytes(4096)
FAT_YENI = bytes((i * 31 + i // 251 + 17) & 255 for i in range(16384))
EXT_ESKI = b'onceki icerik\n'
EXT_YENI = Random(491).randbytes(600 * 1024)
ADIM = re.compile(rb'^D49 ADIM (\w+) (\d+) (\d+)\r?$', re.M)


def yama(metin, once, sonra):
    if metin.count(once) != 1:
        raise ValueError(f'Deney noktası tekil değil: {once}')
    return metin.replace(once, sonra)


def konuk_uret(hedef):
    metin = KAYNAK.read_text(encoding='utf-8')
    metin = yama(metin, '    eğer tani { ver bd_ham_yaz(a,lba,b); }', '''
    eğer tani {
        değişken r: sonuç<mantıksal,metin> = bd_ham_yaz(a,lba,b);
        eşleş r { tamam(v)=>{d49_kes_adim("fat",lba);} hata(e)=>{} }
        ver r;
    }'''.strip('\n'))
    for eski, tur in (
        ('bd_ham_yaz(&değişken ay,a.bas+ofs/512,b)', 'ext'),
        ('ksa_disk(&değişken ay,a.bas+ofs/512,n,adres,doğru)', 'ham'),
        ('bd_flush(&değişken ay);\n        dizi_yaz(a.disk.aygitlar,a.indeks,ay);', 'flush'),
    ):
        if tur == 'flush':
            yeni = eski + '\n        eşleş r { tamam(v)=>{d49_kes_adim("flush",0);} hata(e)=>{} }'
        else:
            yeni = eski + f';\n        eşleş r {{ tamam(v)=>{{d49_kes_adim("{tur}",ofs);}} hata(e)=>{{}} }}'
            eski += ';'
        metin = yama(metin, eski, yeni)
    ayirac = 'eğer bm_esit(oturum_cmd,"giris") veya bm_esit(oturum_cmd,"cikis") veya d.uid<0 {'
    metin = yama(metin, ayirac, '''eğer bm_esit(oturum_cmd,"d49esp") veya bm_esit(oturum_cmd,"d49kes") {
                değişken n: tam64=kd_sayi_arg(kd_kalan(s,oturum_ayrac));
                eğer bm_esit(oturum_cmd,"d49kes") { d49_kes_hazirla(n); }
                değilse {
                    eşleş d49_esp_deney(d,n) { hata(e)=>{kabuk_hata(e);} tamam(v)=>{} }
                }
                ke_kabuk_hazir(ke,d,&değişken p,satir);
            } değilse ''' + ayirac)
    hedef.write_text(metin + '\n' + KALIP.read_text(encoding='utf-8'), encoding='utf-8')


def imaj_uret(w):
    usb, nvme, _ = imajlar(w, {'girdi.bin': EXT_YENI})
    dosya = w / 'tani.fat'
    seyrek_yaz(dosya, tani_esp(usb[0].read(), panik=True))
    esp, _ = gpt(w / 'tani.img', [(dosya, 0, ESP), (usb[1].disk, usb[1].start, DATA)])
    fikstur = w / 'ext2'
    fikstur.mkdir()
    ext = imaj_yap(fikstur, dosyalar={EXT_YOL.lstrip('/'): EXT_ESKI})
    with ext.open('r+b') as f:
        f.truncate(FAT_LEN * 512)
    sata, = gpt(w / 'sata-ext2.img', [(ext, 0, LINUX)])
    return esp, nvme, sata


def sinifla(gercek, eski, yeni):
    if gercek == eski:
        return 'eski'
    if gercek == yeni:
        return 'yeni'
    return 'eksik' if gercek is None else 'yarim'


def fat_icerik(w, veri):
    ayrilan, = unpack_from('<H', veri, 14)
    fat_sektor, = unpack_from('<I', veri, 36)
    ilk, ikinci, son = (512 * (ayrilan + i * fat_sektor) for i in range(3))
    a, b = veri[ilk:ikinci], veri[ikinci:son]

    def oku(veri, kopya):
        try:
            return sinifla(Fat(veri).get(FAT_YOL), FAT_ESKI, FAT_YENI)
        except KeyError:
            return 'eksik'
        except (AssertionError, UnicodeError) as exc:
            (w / f'fat-{kopya}-okuma.log').write_text(str(exc), encoding='utf-8')
            return 'okunamadi'

    if a == b:
        durum = oku(veri, 1)
        return durum, durum, True
    # Gözlem için her tabloyu ayrı kullan. Asıl imaj fsck'ye olduğu gibi gider.
    return (oku(veri[:ikinci] + a + veri[son:], 1),
            oku(veri[:ilk] + b + veri[ikinci:], 2), False)


def konak_oku(w, part, fs, *, onar=False):
    veri = part.read()
    imaj = w / 'kontrol.img'
    seyrek_yaz(imaj, veri)
    try:
        if onar:
            tamir = subprocess.run(['e2fsck', '-fp', imaj], capture_output=True,
                                   env={**os.environ, 'LC_ALL': 'C'}, check=False)
            (w / 'e2fsck-onarim.log').write_bytes(tamir.stdout + tamir.stderr)
            assert tamir.returncode in (0, 1, 2), (tamir.returncode, w / 'e2fsck-onarim.log')
        komut = ['fsck.fat', '-vn'] if fs == 'esp' else ['e2fsck', '-fn']
        sonuc = subprocess.run([*komut, imaj], capture_output=True,
                               env={**os.environ, 'LC_ALL': 'C'}, check=False)
        (w / ('onarim-fsck.log' if onar else 'fsck.log')).write_bytes(sonuc.stdout + sonuc.stderr)
        if sonuc.returncode not in ({0, 1} if fs == 'esp' else {0, 4}):
            raise RuntimeError(f'{fs} fsck çalıştırma hatası {sonuc.returncode}: {w / "fsck.log"}')
        if fs == 'esp':
            return (sonuc.returncode, *fat_icerik(w, veri))
        dump = subprocess.run(['debugfs', '-R', f'cat {EXT_YOL}', imaj],
                              capture_output=True, env={**os.environ, 'LC_ALL': 'C'}, check=False)
        (w / ('onarim-debugfs.log' if onar else 'debugfs.log')).write_bytes(dump.stderr)
        tanilar = [satir for satir in dump.stderr.splitlines() if not satir.startswith(b'debugfs ')]
        if any(b'File not found' in satir for satir in tanilar):
            durum = 'eksik'
        elif dump.returncode or tanilar:
            durum = 'okunamadi'
        else:
            durum = sinifla(dump.stdout, EXT_ESKI, EXT_YENI)
        return sonuc.returncode, durum, '', ''
    finally:
        imaj.unlink()


def dene(w, sablonlar, fs, nokta, *, dogrula=False):
    w.mkdir()
    (w / 'k.elf').symlink_to('../k.elf')
    partlar = []
    for p in sablonlar:
        hedef = w / p.disk.name
        subprocess.run(['cp', '--reflink=auto', '--sparse=always', p.disk, hedef], check=True)
        partlar.append(replace(p, disk=hedef))
    esp, nvme, sata = partlar
    ilk = monotonic()
    try:
        with boot(w, esp, nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
            c = BoruConsole(w, q, p, seri)
            if fs == 'ext2':
                c.run('bagla ext2-rw sata0p1 /mnt/veri', b'')
                c.run(f'd49kes {nokta}', b'')
                komut = 'cp /diskler/usb0p2/bin/girdi.bin /mnt/veri/alt/eski.txt'
            else:
                komut = f'd49esp {nokta}'
            bas = seri.stat().st_size
            c.input(komut)
            beklenen = f'D49 KES {nokta}\n'.encode() if nokta else b'KABUK_HAZIR\n'
            def kesiti_oku():
                with seri.open('rb') as f:
                    f.seek(bas)
                    kesit = f.read()
                return kesit if beklenen in kesit else None

            kesit = wait_for(p, kesiti_oku, seconds=45)
            assert b'HATA' not in kesit, seri
            adimlar = [(a.decode('ascii'), int(n), int(ofs)) for a, n, ofs in ADIM.findall(kesit)]
            assert [a[1] for a in adimlar] == list(range(1, len(adimlar) + 1)), adimlar
            assert adimlar and (not nokta or adimlar[-1][1] == nokta), adimlar
            if nokta:
                q.call('quit')
                assert p.wait(timeout=10) == 0
            else:
                c.expected = c.output()
                c.run('d49kes x', b'')
                c.shutdown()
        sonuc = konak_oku(w, esp if fs == 'esp' else sata, fs)
        if not nokta:
            beklenen = (0, 'yeni', 'yeni', True) if fs == 'esp' else (0, 'yeni', '', '')
            assert sonuc == beklenen, (fs, sonuc, w)
        kurtarma = ''
        if nokta and dogrula:
            rc, icerik, ayna_icerik, _ = sonuc
            assert icerik in {'eski', 'yeni'}, (fs, nokta, sonuc, w)
            if fs == 'esp':
                assert ayna_icerik == icerik, (fs, nokta, sonuc, w)
                with esp.disk.open('rb') as f:
                    f.seek((esp.start + 8) * 512)
                    imza, _, gunluk = unpack_from('<4sII', f.read(12))
                assert imza == b'KGJ1' and gunluk in {0, 1, 3}, (fs, nokta, gunluk, w)
                yeniden = w / 'yeniden'
                yeniden.mkdir()
                (yeniden / 'k.elf').symlink_to('../k.elf')
                with boot(yeniden, esp, nvme, sata, ag_aygitlari=('-nic', 'none')) as (q, p, seri):
                    BoruConsole(yeniden, q, p, seri).shutdown()
                bek = 'yeni' if gunluk == 1 else icerik
                assert konak_oku(yeniden, esp, fs) == (0, bek, bek, True), (fs, nokta, bek, yeniden)
                kurtarma = bek
            else:
                assert konak_oku(w, sata, fs, onar=True) == (0, icerik, '', ''), (fs, nokta, rc, w)
                kurtarma = icerik
        return adimlar, (*sonuc, kurtarma), monotonic() - ilk
    finally:
        for part in partlar:
            part.disk.unlink(missing_ok=True)


def noktalar(taban, tohum, adet):
    """Her dosya sisteminin ilk, ara ve son yazma evrelerini örnekle."""
    rng = Random(tohum)
    adaylar = {fs: len(adimlar) - 1 for fs, adimlar in taban.items()}
    if adet > sum(adaylar.values()):
        raise ValueError(f'{adet} farklı sınır istendi, {sum(adaylar.values())} ölçüldü')
    ext_adet = min(adaylar['ext2'], max(adet // 2, adet - adaylar['esp']))
    secim = []
    for fs, sayi in [('esp', adet - ext_adet), ('ext2', ext_adet)]:
        boy = adaylar[fs]
        for i in range(sayi):
            secim.append((fs, rng.randrange(1 + i * boy // sayi, 1 + (i + 1) * boy // sayi)))
    rng.shuffle(secim)
    return secim


def kos(w, tohum, adet, deneme, isci, dogrula):
    sablonlar = imaj_uret(w)
    taban = {}
    for fs in ('esp', 'ext2'):
        taban[fs], *_ = dene(w / f'{fs}-tam', sablonlar, fs, 0)
        with (w / f'{fs}-sira.csv').open('w', encoding='utf-8', newline='') as f:
            csv.writer(f).writerows(taban[fs])
        print(f'{fs} tamamlandı: {len(taban[fs])} kesme sınırı', flush=True)
    secim = [('esp', 1), ('ext2', 1)] if deneme else noktalar(taban, tohum, adet)

    def satir(secili):
        fs, nokta = secili
        alt = w / f'{fs}-{nokta:03}'
        adimlar, sonuc, sure = dene(alt, sablonlar, fs, nokta, dogrula=dogrula)
        assert adimlar == taban[fs][:nokta], (fs, nokta, alt / 'dalga12.seri')
        tur, _, adres = adimlar[-1]
        return tohum, fs, nokta, tur, adres, *sonuc, f'{sure:.3f}'

    with (w / 'kesintiler.csv').open('w', encoding='utf-8', newline='') as f, \
            ThreadPoolExecutor(max_workers=isci) as havuz:
        kayit = csv.writer(f)
        kayit.writerow(('tohum', 'fs', 'nokta', 'yazim', 'adres', 'fsck_rc', 'dosya',
                       'fat2_dosya', 'fat_aynalari_esit', 'onarilan_dosya', 'sure_sn'))
        for sonuc in havuz.map(satir, secim):
            kayit.writerow(sonuc)
            f.flush()
    print(f'QMP quit: {len(secim)} kesinti, tohum={tohum}, tablo: {w / "kesintiler.csv"}', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dizin', type=Path)
    ap.add_argument('--konuk-uret', action='store_true')
    ap.add_argument('--tohum', type=int, default=49)
    ap.add_argument('--adet', type=int, default=50)
    ap.add_argument('--deneme', action='store_true')
    ap.add_argument('--isci', type=int, default=1)
    ap.add_argument('--dogrula', action='store_true', help='Konuk ve konak kurtarmasından sonraki içeriği denetle')
    args = ap.parse_args()
    dizin = args.dizin.resolve()
    if not dizin.is_relative_to(KOK / 'build') or args.adet < 1 or args.isci < 1:
        ap.error('Deney dizini build/ altında olmalı ve sayılar pozitif olmalı')
    if args.konuk_uret:
        konuk_uret(dizin / KAYNAK.name)
    else:
        kos(dizin, args.tohum, args.adet, args.deneme, args.isci, args.dogrula)
