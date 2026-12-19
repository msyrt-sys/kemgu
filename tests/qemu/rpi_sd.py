"""Yalnız geçici MBR imajının ilk FAT32 bölümü."""
import struct
from fat_yazici import fat_taban, bolumden_oku, MERHABA

BAS = 2048
BOY = 131072


def hazirla(w):
    disk = w/'sd.img'
    mbr = bytearray(512)
    mbr[510:] = b'\x55\xaa'
    mbr[450] = 12
    struct.pack_into('<II', mbr, 454, BAS, BOY)
    with disk.open('wb') as f:
        f.write(mbr)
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
    print('SD blok yazma sayısı', iz.count('sdcard_write_block'))
    assert iz.count('sdcard_write_block') == int(yaz)
    with disk.open('rb') as f:
        f.seek(BAS*512)
        b = f.read(BOY*512)
    assert bolumden_oku(b, 'merhaba.txt') == (YENI if yaz else MERHABA)
    ilk = fat_taban(gpt=True, toplam=BOY)
    if yaz:
        assert ilk.count(MERHABA) == 1
        i = ilk.index(MERHABA)
        ilk[i:i+len(MERHABA)] = YENI
    assert b == ilk
    print('SD FAT32', 'RW' if yaz else 'RO', 'bölüm birebir')
