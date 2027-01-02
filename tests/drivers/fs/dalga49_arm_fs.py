"""ARM QEMU'da FAT /ev ve ext2 yazma kesintisi deneyi."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import csv
from dataclasses import replace
from pathlib import Path
from struct import pack_into, unpack_from
import subprocess

from ag_arm_derle import derle
from arm_kabuk_parite import ArmKabuk, ISTEM
from bekle import bekle, qmp_baglan
from dalga12_fat import Fat
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import Qmp, fsck
from dalga49_kesinti import ADIM, EXT_ESKI, EXT_YENI, EXT_YOL, LINUX, konak_oku, noktalar, sinifla, yama
from ext2_meta_kahin import imaj_yap
from fat_yazici import seyrek_yaz
from fsck_qmp import imaj
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat


HOOK = '''
küresel değişken av49_adet: tam64=0;
küresel değişken av49_nokta: tam64=0;
küresel değişken av49_etkin: mantıksal=yanlış;
işlev av49_adim(tur: metin,lba: tam64) {
    güvensiz {
        eğer değil av49_etkin { ver; }
        av49_adet=av49_adet+1;
        ekran_cift_yaz(metin_birlestir("D49 ADIM ",metin_birlestir(tur,metin_birlestir(" ",
             metin_birlestir(tam_metin(av49_adet),metin_birlestir(" ",tam_metin(lba)))))));
        eğer av49_adet==av49_nokta {
            ekran_cift_yaz(metin_birlestir("D49 KES ",tam_metin(av49_nokta)));
            iken doğru { satıriçi_asm { mimari: arm64 şablon: r#"wfe"# } }
        }
    }
}
'''
FAT_ESKI = b'FAT eski veri\n'
FAT_YENI = EXT_YENI[:16384]


def konuk(w, ad, kaynak):
    s = kaynak.read_text(encoding='utf-8')
    bas = s.index('işlev av_fat_durum(')
    son = s.index('işlev kv_ext2_zaman(', bas)
    yazma = s[bas:son]
    for once, tur, adres in (
        ('eğer vblk_flush(base)!=0 { ver hata("FAT32 durum flush"); }', 'durum', '0'),
        ('eğer vblk_zincir(base,lba,1,n*512)!=0 { ver hata("FAT32 toplu yazma"); }', 'fat', 'lba'),
        ('eğer vblk_yaz(base,lba)!=0 { ver hata("FAT32 yazma"); }', 'fat', 'lba'),
        ('eğer yazildi ve vblk_flush(base)!=0 { ver hata("FAT32 flush"); }', 'evre', 'asama olarak tam64'),
        ('eğer vblk_yaz((*a).disk.taban,(*a).bas+ofs/512+((i/512) olarak tam64))!=0 { ver hata("ext2 VirtIO yazma"); }',
         'ext', 'ofs+ (i olarak tam64)'),
        ('eğer vblk_flush((*a).disk.taban)!=0 { ver hata("ext2 VirtIO flush"); }', 'flush', '0'),
    ):
        yazi = f'av49_adim("{tur}",{adres});'
        if tur == 'evre':
            yazi = f'eğer yazildi {{ {yazi} }}'
        yazma = yama(yazma, once, f'{once}\n        {yazi}')
    s = s[:bas] + yazma + s[son:]
    bas = s.index('işlev av_tek_komut(')
    son = s.index('\nişlev ', bas + 1)
    komut = s[bas:son]
    yer = 'değişken cmd: metin=kb_coz(kd_bas('
    satir = next(a for a in komut.splitlines() if yer in a)
    komut = yama(komut, satir, satir + '''
    eğer bm_esit(cmd,"d49yaz") {
        değişken arg: metin=kd_kalan(s,ayir);
        değişken ayr: tam32=kd_bosluk(arg);
        değişken kaynak: metin=kd_bas(arg,ayr);
        değişken hedef: metin=kd_kalan(arg,ayr);
        eşleş kd_yol(d,kaynak) { hata(e)=>{ver hata(e);} tamam(y)=>{
            eşleş kv_tum(d,y,1048576) { hata(e)=>{ver hata(e);} tamam(b)=>{
                ver av_yol_yaz(d,hedef,b,yanlış);
            } }
        } }
    }
    eğer bm_esit(cmd,"d49kes") {
        güvensiz {
            av49_etkin=doğru; av49_adet=0; av49_nokta=0;
            değişken i: tam32=7;
            iken i<metin_uzunluk(s) {
                av49_nokta=av49_nokta*10+(metin_bayt(s,i) olarak tam64)-48; i=i+1;
            }
        }
        ver tamam(doğru);
    }''')
    dosya = w / 'kem_os_comb.kem'
    dosya.write_text(s[:bas] + komut + s[son:] + '\n' + HOOK, encoding='utf-8')
    return derle(w / 'arm', Path('build') / ad, dosya)


@contextmanager
def konuk_ac(w, cekirdek, disk, seri_adi):
    seri = w / seri_adi
    soket = w / 'qmp'
    argv = komut(['-display', 'none', '-kernel', str(cekirdek),
                  '-monitor', 'none', '-nic', 'none', '-no-reboot', '-serial', 'stdio',
                  '-qmp', f'unix:{soket},server=on,wait=off', '-global',
                  'virtio-mmio.force-legacy=false', '-drive',
                  f'file={disk},format=raw,if=none,id=d0,cache=writeback',
                  '-device', 'virtio-blk-device,drive=d0'])
    with seri.open('wb') as f, qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p, \
            qmp_baglan(soket, p) as bag, bag.makefile('rwb', buffering=0) as qmp:
        try:
            yield ArmKabuk(seri, p), Qmp(qmp, qmp)
        finally:
            soket.unlink(missing_ok=True)


def kapat(c, q):
    q.call('quit')
    assert c.surec.wait(timeout=10) == 0


def fikstur(w):
    esp, fat = (w / ad for ad in ('esp.fat', 'veri.fat'))
    dosyali_fat(esp, {})
    dosyali_fat(fat, {'': {'eski.txt': FAT_ESKI, 'girdi.bin': EXT_YENI, 'fat.bin': FAT_YENI}})
    ext = imaj_yap(w, dosyalar={EXT_YOL.lstrip('/'): EXT_ESKI})
    with ext.open('r+b') as f:
        f.truncate(fat.stat().st_size)
    return gpt(w / 'asli.img', [(esp, 0, ESP), (fat, 0, DATA), (ext, 0, LINUX)])


def fat_icerikleri(veri):
    bayt, = unpack_from('<H', veri, 11)
    ayrilmis, = unpack_from('<H', veri, 14)
    uzunluk, = unpack_from('<I', veri, 36)
    ilk = ayrilmis * bayt
    ikinci = ilk + uzunluk * bayt
    son = ikinci + uzunluk * bayt
    a, b = veri[ilk:ikinci], veri[ikinci:son]
    if a == b:
        kopyalar = (veri,)
    else:
        kopyalar = (veri[:ikinci] + a + veri[son:], veri[:ilk] + b + veri[ikinci:])
    return tuple(sinifla(Fat(kopya).get('/eski.txt'), FAT_ESKI, FAT_YENI) for kopya in kopyalar)


def dene(w, cekirdek, parcalar, fs, nokta):
    w.mkdir()
    disk = w / 'test.img'
    subprocess.run(['cp', '--reflink=auto', '--sparse=always', parcalar[0].disk, disk], check=True)
    _, fat, ext = (replace(p, disk=disk) for p in parcalar)
    with konuk_ac(w, cekirdek, disk, 'kesinti.seri') as (c, q):
        c.bekle(ISTEM, sure=30)
        if fs == 'ext2':
            c.komut('bagla ext2-rw virtio0p3 /mnt/veri', b'')
            emir = 'd49yaz /ev/girdi.bin /mnt/veri/alt/eski.txt'
        else:
            emir = 'd49yaz /ev/fat.bin /ev/eski.txt'
        c.komut(f'd49kes {nokta}', b'')
        if nokta:
            c.yaz(emir.encode() + b'\n')
            beklenen = f'D49 KES {nokta}\n'.encode()
            sonuc = bekle('kesinti işareti', lambda: c.seri.read_bytes()[c.konum:],
                          lambda b: beklenen in b.replace(b'\r\n', b'\n'), sure=30, surec=c.surec)
        else:
            sonuc = c.komut(emir, sure=30)
        kapat(c, q)
    adimlar = [(tur.decode(), int(n), int(lba)) for tur, n, lba in ADIM.findall(sonuc)]
    assert adimlar and (not nokta or len(adimlar) == nokta), (fs, nokta, c.seri)
    if fs == 'ext2':
        _, icerik, *_ = konak_oku(w, ext, 'ext2', onar=bool(nokta))
        assert icerik in ({'eski', 'yeni'} if nokta else {'yeni'}), (fs, nokta, icerik)
        durum = 'e2fsck'
    else:
        once = fat.read()
        with konuk_ac(w, cekirdek, disk, 'tekrar.seri') as (c, q):
            acilis = c.bekle(ISTEM, sure=30)
            kapat(c, q)
        sonra = fat.read()
        sahip = fat_icerikleri(sonra)
        assert set(sahip) <= ({'eski', 'yeni'} if nokta else {'yeni'}), (fs, nokta, sahip)
        icerik = '/'.join(sahip)
        if b'ARM FSCK salt okunur:' in acilis:
            assert nokta and sonra == once, (fs, nokta)
            durum = 'salt-okunur'
        else:
            fsck(w, fat, 'onarim-sonrasi')
            (w / "dalga12-onarim-sonrasi.fat").unlink(missing_ok=True)
            durum = 'onarildi' if b'ARM FSCK onarilan' in acilis else 'temiz'
    disk.unlink()
    return adimlar, icerik, durum


def kirli_dene(w, cekirdek, kip):
    w.mkdir()
    fat = imaj(w, kip)
    b = bytearray(fat.read_bytes())
    yedek = int.from_bytes(b[50:52], 'little') * 512
    b[65] |= 1
    b[yedek + 65] |= 1
    seyrek_yaz(fat, b)
    disk = w / 'kirli.img'
    parca, = gpt(disk, [(fat, 0, DATA)])
    with konuk_ac(w, cekirdek, disk, 'seri') as (c, q):
        acilis = c.bekle(ISTEM, sure=30)
        if kip == 'sahipsiz':
            assert b'ARM FSCK onarilan 3\n' in acilis, c.seri
            c.komut('yaz /ev/yeni.txt tamam', b'')
        else:
            assert b'ARM FSCK salt okunur: capraz zincir veya dongu\n' in acilis, c.seri
            assert b'HATA' in c.komut('yaz /ev/yeni.txt tamam')
        kapat(c, q)
    if kip == 'sahipsiz':
        assert Fat(parca.read()).get('/yeni.txt') == b'tamam'
        fsck(w, parca, 'kirli-onarim')
    else:
        assert parca.read() == b


def yedeksiz_dene(w, cekirdek):
    w.mkdir()
    fat = w / 'yedeksiz.fat'
    dosyali_fat(fat, {})
    with fat.open('r+b') as f:
        b = bytearray(f.read(512))
        pack_into('<H', b, 50, 0)
        f.seek(0)
        f.write(b)
    disk = w / 'yedeksiz.img'
    parca, = gpt(disk, [(fat, 0, DATA)])
    with konuk_ac(w, cekirdek, disk, 'seri') as (c, q):
        assert b'ARM FSCK' not in c.bekle(ISTEM, sure=30)
        c.komut('yaz /ev/yeni.txt tamam', b'')
        kapat(c, q)
    assert Fat(parca.read()).get('/yeni.txt') == b'tamam'


def kos(w, ad, kaynak, adet, isci, deneme):
    w.mkdir()
    cekirdek = konuk(w, ad, kaynak)
    kirli_dene(w / 'onar', cekirdek, 'sahipsiz')
    kirli_dene(w / 'salt', cekirdek, 'capraz')
    yedeksiz_dene(w / 'yedeksiz', cekirdek)
    parcalar = fikstur(w)
    taban = {fs: dene(w / f'{fs}-tam', cekirdek, parcalar, fs, 0)[0] for fs in ('esp', 'ext2')}
    secim = [('esp', 1), ('ext2', 1)] if deneme else noktalar(taban, 49, adet)

    def olc(secili):
        fs, nokta = secili
        adimlar, icerik, durum = dene(w / f'{fs}-{nokta}', cekirdek, parcalar, fs, nokta)
        assert adimlar == taban[fs][:nokta]
        return 'fat32' if fs == 'esp' else fs, nokta, *adimlar[-1], icerik, durum

    with (w / 'kesintiler.csv').open('w', encoding='utf-8', newline='') as f, \
            ThreadPoolExecutor(max_workers=isci) as havuz:
        kayit = csv.writer(f, lineterminator='\n')
        kayit.writerow(('fs', 'nokta', 'evre', 'adim', 'adres', 'dosya', 'kurtarma'))
        for s in havuz.map(olc, secim):
            kayit.writerow(s)
            f.flush()
    print(f'ARM {ad}: {len(secim)} kesinti, 3 yetim küme onarıldı, çapraz zincire yazılmadı', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('--kaynak', type=Path, default=Path('build/kem_os_comb.kem'))
    p.add_argument('--adet', type=int, default=50)
    p.add_argument('--isci', type=int, default=2)
    p.add_argument('--deneme', action='store_true')
    a = p.parse_args()
    w = a.dizin.resolve()
    if not w.is_relative_to(Path('build').resolve()):
        p.error('Deney imajları build/ altında olmalı')
    ad = 'codegen'
    kos(w / ad, ad, a.kaynak, a.adet, a.isci, a.deneme)
