"""Çekirdek hız işlerinin konak kapısı: her hızlı yol yalın tanımıyla, sonra bozulmuş haliyle koşar."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from ortak import fikstur, kes

VFS = 'test/ornekler/kem_os_vfs_ortak.kem'
BLOK = 'test/ornekler/kem_os_x86_blok_ortak.kem'


def oku(p):
    return Path(p).read_text(encoding='utf-8')


def isler():
    b = 'ortak/bayt.kem'
    yield 'crc', (
        ('disk/crc32.kem', 'n4=n5^(x>>45)^(x<<44);', 'n4=n5^(x>>45)^(x<<43);', {1}),
        ('disk/crc32.kem', 'n5=x>>20;', 'n5=0;', {1}),
        ('disk/crc32.kem', 'değişken son: tam64=bas+n-40;', 'değişken son: tam64=bas+n-32;', {1}),
        ('disk/crc32.kem', 'eğer n > dizi_boyut(b) - ofs { ver 0; }', '', {6, -6, 134}),
        (b, 'eğer n<1 veya değil bayt_sinirda(b,bas,n) { ver 0; }', 'eğer n<1 { ver 0; }', {7}),
    ), None, ()
    yield 'bayt', (
        (b, '(bayt_ham(a+3) olarak tam64)<<24', '(bayt_ham(a+3) olarak tam64)<<23', {2}),
        (b, 'bayt_ham_yaz(a+3,v>>24)', 'bayt_ham_yaz(a+3,v>>16)', {3}),
        (b, 'eğer a!=0 { bayt_ham_yaz(a,v); bayt_ham_yaz(a+1,v>>8); ver; }',
         'eğer a!=0 { bayt_ham_yaz(a,v); bayt_ham_yaz(a+1,v); ver; }', {4}),
        (b, 'iken k+32<=n {', 'iken k+24<=n {', {7, 9}),
        (b, '*p0=0; *p1=0; *p2=0; *p3=0; k=k+32;', '*p0=0; *p1=0; *p2=0; *p3=1; k=k+32;', {7, 8}),
        (b, 'eğer *p!=*q { ver yanlış; }', '', {10}),
        (b, 'eğer dizi_boyut(y)!=n { ver yanlış; }', '', {11, -6, 134}),
    ), None, '1234'
    yield 'onbellek', (
        (None, 'eğer dizi_al(c.kayitlar,i).kirli { kalan=kalan-1; }', 'kalan=kalan-1;', {2}),
        (None, 'i=dizi_al(c.sonra,i); adim=adim-1;', 'i=dizi_al(c.once,i); adim=adim-1;', {2, 3}),
    ), oku('drivers/blok/onbellek.kem'), ()
    yield 'zincir', (
        (None, 'eğer son>=268435448 { ver xs; } c=son;', 'ver xs;', {9}),
        (None, '        i=0;\n        eşleş sonraki(s,c,&değişken iz) {\n            hata(e)=>{ ver xs; }',
         '        i=0; c=c+1;\n        eşleş sonraki(s,c,&değişken iz) {\n            hata(e)=>{ ver xs; }', {4, 9, 10}),
        (None, 'değilse { için eski: gezilen { eğer eski == c { ver hata("fat dongu"); } } }', '', {3, 5}),
    ), oku('drivers/fs/fat32_sektor.kem'), ()
    yield 'yazici', (
        (None, 'eğer k/128 != fat_no {', 'eğer fat_no < 0 {', {3, 4, 5}),
        (None, 'değilse { için eski: sonuc { eğer eski == k { ver hata("FAT dongu"); } } }', '', {9}),
        (None, 'eğer k > en_buyuk { en_buyuk=k; }', 'eğer k != en_buyuk { en_buyuk=k; }', {9}),
        (None, 'eğer k < 2 veya k-2 >= s.bpb.kume_sayisi veya k/128 >= s.bpb.fat_sektor { ver hata("FAT kume siniri"); }\n        eğer',
         'eğer', {11}),
    ), oku('drivers/fs/fat32_sektor_yaz.kem'), ()
    yield 'iz', (
        (None, 'z%64==(k.indeks olarak tam64) ve ', '', {8}),
        (None, 'eğer dizi_boyut(f.kayitlar)!=0 veya ', 'eğer ', {10}),
        (None, 'lba>=0 ve lba<k.bpb.toplam_sektor', 'lba<k.bpb.toplam_sektor', {8}),
        (None, 'kd_isabet(d,k.indeks,z/64)', 'kd_isabet(d,k.indeks,lba)', {5, 6}),
        (None, 'd.izler[0]=(yer%KV_IZ+1) olarak tam64;', 'd.izler[0]=(yer+1) olarak tam64;', {-6, 134}),
    ), kes(oku(VFS), 'sabit KV_IZ:', 'işlev kv_bilgi('), ()
    yield 'sur', (
        (None, ' d.aygit.durum=BlokCesidi::Ahci(s);\n', '', {2}),
        (None, ' d.aygit.durum=BlokCesidi::Nvme(s);\n', '', {12}),
        (None, 'y.basarili=bm_gc_olay_bekle(us,0,0); ver y;', 'bm_gc_olay_bekle(us,0,0); ver y;', {3}),
        (None, 'kem_mmio_oku32(d.bar+ofs)', 'kem_mmio_oku32(ofs)', {3}),
        (None, 'eğer surucu_init_asim(son) { ver hata("surucu init zaman asimi"); }', '', {6}),
    ), kes(oku(BLOK), 'işlev bd_ic_yurut(', 'işlev bd_sur_sinirli('), ()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    with TemporaryDirectory(dir='build', prefix='o220-') as td:
        w = Path(td).resolve()
        with ThreadPoolExecutor(3) as h:
            for r in [h.submit(fikstur, w/ad, ad, boz, k, u) for ad, boz, k, u in isler()
                      if len(sys.argv) < 2 or ad in sys.argv[1:]]:
                r.result()
    print('OSHIZ220 OK')
