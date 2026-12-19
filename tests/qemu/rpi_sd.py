"""Yalnız geçici MBR imajının ilk FAT32 bölümü."""
import re
import struct
from fat_yazici import fat_taban, bolumden_oku, MERHABA

BAS = 2048
BOY = 131072


def kayit():
    mbr = bytearray(512)
    mbr[510:] = b'\x55\xaa'
    mbr[450] = 12
    struct.pack_into('<II', mbr, 454, BAS, BOY)
    return mbr


def hazirla(w):
    disk = w/'sd.img'
    with disk.open('wb') as f:
        f.write(kayit())
        f.seek(BAS*512)
        f.write(fat_taban(gpt=True, toplam=BOY))
        f.truncate(128*1024*1024)
    return disk

YENI = b'KEMGU' + b'!'*(len(MERHABA)-5)


def komutlar(q, p, seri, komut, yaz):
    yol = b'/diskler/sd0p1/merhaba.txt'

    def yap(s):
        return komut(p, seri, s)

    def say():
        return sum(d['stats']['wr_operations'] for d in q.call('query-blockstats'))

    assert MERHABA+b' SD OK' in yap(b'oku '+yol)
    veri = bytes((i*7+3) & 255 for i in range(1300))
    assert veri+b' SD OK' in yap(b'oku /diskler/sd0p1/dalga8.txt')
    assert b'SD hata' in yap(b'oku /diskler/sd0p1/yok.txt')
    assert b'SD hata' in yap(b'yaz '+yol+b' kisa')
    assert say() == 0
    yanit = yap(b'yaz '+yol+b' '+YENI)
    assert (b' SD OK' if yaz else b'SD hata') in yanit, yanit
    if not yaz:
        assert say() == 0
    assert (YENI if yaz else MERHABA)+b' SD OK' in yap(b'oku '+yol)


def denetle(disk, yaz, w):
    iz = (w/'sd.log').read_text(encoding='utf-8')
    komutlar = [(int(no), int(arg, 16)) for no, arg in
                re.findall(r'sdhci_send_command CMD(\d+) ARG\[0x([0-9a-fA-F]+)\]', iz)]
    assert [n for n, _ in komutlar[:3]] == [0, 8, 55] and komutlar[1][1] == 0x1aa
    i = 2
    while komutlar[i:i+2] == [(55, 0), (41, 0x40ff8000)]:
        i += 2
    assert i > 2 and [n for n, _ in komutlar[i:i+5]] == [2, 3, 7, 16, 55]
    assert komutlar[i+5:i+8] == [(6, 2), (6, 0x80fffff1), (17, 0)]
    assert sum(n == 24 for n, _ in komutlar) == int(yaz)
    print('SD blok yazma sayısı', iz.count('sdcard_write_block'))
    assert iz.count('sdcard_write_block') == int(yaz)
    with disk.open('rb') as f:
        # MBR, bölüm öncesi boşluk ve tüm kuyruk dahil imajın sınırlarını da karşılaştır.
        assert disk.stat().st_size == 128*1024*1024
        assert f.read(BAS*512) == kayit() + bytes((BAS-1)*512)
        b = f.read(BOY*512)
        while parca := f.read(1024*1024):
            assert parca == bytes(len(parca)), f.tell()-len(parca)
    assert bolumden_oku(b, 'merhaba.txt') == (YENI if yaz else MERHABA)
    ilk = fat_taban(gpt=True, toplam=BOY)
    if yaz:
        assert ilk.count(MERHABA) == 1
        i = ilk.index(MERHABA)
        ilk[i:i+len(MERHABA)] = YENI
    assert b == ilk
    print('SD FAT32', 'RW' if yaz else 'RO', '128 MiB imaj birebir')
