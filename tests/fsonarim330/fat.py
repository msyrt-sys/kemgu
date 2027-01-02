"""FAT32: uzun zincir, uzak konum ve harf eşlemesi."""
import random
import struct
import subprocess
import sys

K = sys.modules.get('kapi') or sys.modules['__main__']
sys.path.insert(0, str(K.KOK/'tests/qemu'))
from dalga12_fat import Fat  # noqa: E402

SON = 0x0FFFFFFF


def imaj(w, zincir, *, mib=40, dongu=None, ad='a.img'):
    """Kökte zinciri verilen BUYUK.BIN. Küme 512 bayt."""
    yol = w/ad
    with yol.open('wb') as f:
        f.truncate(mib << 20)
    subprocess.run(['mkfs.fat', '-F32', '-s1', '-S512', yol], check=True, stdout=subprocess.DEVNULL)
    if zincir:
        with yol.open('r+b') as f:
            b = f.read(4096)
            ayr, = struct.unpack_from('<H', b, 14)
            fs, = struct.unpack_from('<I', b, 36)
            f.seek(ayr*512)
            fat = bytearray(f.read(fs*512))
            for k, n in zip(zincir, [*zincir[1:], SON if dongu is None else zincir[dongu]]):
                struct.pack_into('<I', fat, k*4, n)
            for i in range(2):
                f.seek((ayr+i*fs)*512)
                f.write(fat)
            kayit = bytearray(b'BUYUK   BIN'+bytes(21))
            kayit[11] = 32
            struct.pack_into('<HHHI', kayit, 22, 0, 0x5a21, zincir[0] & 65535, len(zincir)*512)
            struct.pack_into('<H', kayit, 20, zincir[0] >> 16)
            f.seek((ayr+2*fs)*512)
            f.write(kayit)
            bos, = struct.unpack_from('<I', b, 512+488)
            for s in (1, 7):
                f.seek(s*512+488)
                f.write(struct.pack('<II', bos-len(zincir), 2))
    return yol


def parcali(n, tohum):
    """Komşuları uzak düşen zincir. İlk kümesi 3."""
    xs = list(range(4, n+3))
    random.Random(tohum).shuffle(xs)
    return [3]+xs


@K.sinama
def uzun_zincir(w):
    """F1: 2048 kümeden uzun dosya silinir ve değiştirilir."""
    duz = list(range(3, 20003))
    (w/'yeni').write_bytes(b'kisa yeni icerik'*200)
    for ad, zincir in (('duz', duz), ('parcali', parcali(6000, 1)), ('ters', [3]+list(range(9000, 3, -1)))):
        for islem in ('sil', 'degis'):
            y = imaj(w, zincir)
            K.fsck(y)
            kod, c = K.kos(w, 'fat', y, islem, '/BUYUK.BIN', *(['yeni'] if islem == 'degis' else []))
            assert kod == 0, ('uzun zincir', ad, islem, c)
            K.fsck(y)
            fat = Fat(y.read_bytes())
            fat.verify_info()
            kok = fat.get('/BUYUK.BIN') if islem == 'degis' else fat.directory(fat.root)
            assert kok == ((w/'yeni').read_bytes() if islem == 'degis' else {}), ('uzun zincir', ad, islem)


@K.sinama
def uzun_dongu(w):
    """Uzun zincirdeki döngü eskisi gibi açık hata verir ve imajı değiştirmez."""
    for zincir, yer in ((list(range(3, 6003)), 4000), (parcali(5000, 2), 10), (parcali(3000, 3), 0)):
        y = imaj(w, zincir, dongu=yer)
        once = y.read_bytes()
        kod, c = K.kos(w, 'fat', y, 'sil', '/BUYUK.BIN')
        assert (kod, c) == (1, 'HATA FAT dongu\n'), ('uzun döngü', kod, c)
        assert y.read_bytes() == once, 'uzun döngü: imaj değişti'


def beklenen(y, zincir, ofs):
    b = y.open('rb').read(64)
    ilk = struct.unpack_from('<H', b, 14)[0]+2*struct.unpack_from('<I', b, 36)[0]
    out = []
    for i in range(ofs//512, ofs//512+8):
        l = ilk+zincir[i]-2
        if out and sum(out[-1]) == l:
            out[-1][1] += 1
        else:
            out.append([l, 1])
    return 'P'+''.join(f' {a}+{n}' for a, n in out)


@K.sinama
def uzak_konum(w):
    """F10: dosya boyu içindeki her konum okunur, geri ve ileri atlama da."""
    for ad, zincir, mib, bas in (('düz', range(3, 70003), 40, None), ('parçalı', parcali(3000, 4), 40, None),
                                 # FAT, sektör önbelleğinden büyük. Yalnız üstveri baytları okunur.
                                 ('geniş', range(3, 600003), 320, 8 << 20)):
        y = imaj(w, list(zincir), mib=mib)
        if bas:
            with y.open('r+b') as f:
                f.truncate(bas)
        boy = len(zincir)*512
        konumlar = {(boy-8192)//4096*4096, boy//2//4096*4096} | ({16_850_944} if ad == 'düz' else set())
        for ofs in sorted(konumlar):
            for kip in ('imlec', 'duz'):
                kod, c = K.kos(w, 'fat', y, 'oku', boy, ofs, kip)
                assert kod == 0, ('uzak konum', ad, ofs, kip, c)
                satir = c.split('\n')
                assert satir[:6:2] == [beklenen(y, zincir, o) for o in (ofs, ofs//2, ofs+4096)], ('uzak konum', ad, ofs, kip, c)
                # Zincir başına iki yürüyüş işaretçisi: fazladan okuma yok.
                ilk_tur = int(satir[1].split()[1])
                sinir = (ofs+4096)//512//128+2 if ad == 'düz' else 2*len(zincir)
                assert ilk_tur <= sinir, ('uzak konum okuma sayısı', ad, ofs, ilk_tur, sinir)
        y.unlink()


@K.sinama
def uzak_dongu(w):
    # Yavaş işaretçi iki adımda bir yürür: döngü en geç 10.000. adımda görülür.
    for yer in (100, 4999):
        y = imaj(w, list(range(3, 5003)), dongu=yer)
        for kip in ('imlec', 'duz'):
            kod, c = K.kos(w, 'fat', y, 'oku', 30000*512, 20000*512, kip)
            assert (kod, c) == (1, 'HATA fat dongu\n'), ('uzak döngü', yer, kip, c)


@K.sinama
def harf(w):
    """F2: I ile i, FAT'ta aynı harf. ı ile i ayrı kalır, Türkçe adlar eşlenir."""
    y = imaj(w, None)
    (w/'v').write_bytes(b'x'*700)

    def bul(ad):
        kod, c = K.kos(w, 'fat', y, 'bul', '/'+ad)
        return c.split('\n')[0] if kod == 0 else c.strip()
    for ad in ('File.txt', 'Image-é-file.jpeg', 'ısı ölçümü.txt', 'İğde.txt', 'INFO.TXT'):
        assert K.kos(w, 'fat', y, 'yaz', '/'+ad, 'v')[0] == 0, ('harf yaz', ad)
    for ad, var in (('FILE.TXT', 'File.txt'), ('file.txt', 'File.txt'), ('image-É-FILE.JPEG', 'Image-é-file.jpeg'),
                    ('ISI ÖLÇÜMÜ.TXT', 'ısı ölçümü.txt'), ('iğde.TXT', 'İğde.txt'), ('İĞDE.txt', 'İğde.txt'),
                    ('info.txt', 'INFO.TXT'), ('ınfo.txt', 'INFO.TXT')):
        assert bul(ad) == var, ('harf bul', ad, bul(ad))
        kod, c = K.kos(w, 'fat', y, 'yaz', '/'+ad, 'v')
        assert (kod, c) == (1, 'HATA var\n'), ('harf ikinci kayıt', ad, c)
    for ad in ('isi ölçümü.txt', 'fıle.txt', 'ığde.txt'):
        assert bul(ad) == 'HATA bulunamadi', ('harf ayrı', ad, bul(ad))
    # Küçük ı ile i yan yana durur. Her ad kendi dosyasını bulur.
    assert K.kos(w, 'fat', y, 'yaz', '/isi ölçümü.txt', 'v')[0] == 0
    assert (bul('isi ölçümü.txt'), bul('ısı ölçümü.txt')) == ('isi ölçümü.txt', 'ısı ölçümü.txt')
    K.fsck(y)
    assert len(Fat(y.read_bytes()).directory(2)) == 6


K.boz('uzun_zincir', 'drivers/fs/fat32_sektor_yaz.kem', 'ver b.kume_sayisi olarak tam32;', 'ver 2048;')
K.boz('uzun_dongu', 'drivers/fs/fat32_sektor_yaz.kem', 'eğer sonuc[durak-1]==k {', 'eğer yanlış {')
K.boz('uzak_konum', 'fat.kem', 'sinir=sinir+2*(ofs/kb);', '')
K.boz('uzak_konum', 'fat.kem', 'fat_sektor_yer_ac(f);', '')
K.boz('uzak_konum', 'fat.kem', 'f.imlec_etkin=etkin;', '')
K.boz('uzak_dongu', 'drivers/fs/fat32_sektor.kem', 's.imlec_kume=onceki; s.imlec_yavas=yavas;', 's.imlec_kume=onceki; s.imlec_yavas=2;')
K.boz('harf', 'drivers/fs/yol_harf.kem', ' veya ascii_kucuk(a)==ascii_kucuk(b)', '')
K.boz('harf', 'drivers/fs/yol_harf.kem', 'ver fat_alt(a)==fat_alt(b) veya ', 'ver ')
K.boz('harf', 'drivers/fs/yol_harf.kem', 'x[i]<128 veya y[i]<128 veya', 'doğru veya')
