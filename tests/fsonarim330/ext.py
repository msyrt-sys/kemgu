"""ext2: yazım sırası, zaman, ham bayt adları ve dizin sınırı. Kâhin: e2fsck ve debugfs."""
import random
import re
import shutil
import struct
import subprocess
import sys

K = sys.modules.get('kapi') or sys.modules['__main__']
SAAT, ESKI = 1_800_000_000, 1_600_000_000


def debugfs(imaj, *komutlar, yaz=False):
    r = subprocess.run(['debugfs', *(['-w'] if yaz else []), '-f', '-', imaj], input='\n'.join(komutlar).encode(),
                       capture_output=True, check=True)
    return r.stdout


def imaj(w, ad, *, blok=1024, boy=4096, inode=128, tohum=()):
    p = w/ad
    p.unlink(missing_ok=True)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-b', str(blok), '-I', str(inode), '-N', '512',
                    '-O', '^resize_inode,^dir_index', p, str(boy)], check=True)
    debugfs(p, *tohum, yaz=True)
    # debugfs bağ sayılarını güncellemez. Başlangıç imajı temiz olmalı.
    subprocess.run(['e2fsck', '-fy', p], capture_output=True)
    return p


def e2fsck(p):
    r = subprocess.run(['e2fsck', '-fn', p], capture_output=True, text=True, errors='replace')
    return r.returncode, r.stdout


def temiz(p):
    kod, c = e2fsck(p)
    assert kod == 0, ('e2fsck', c[-700:])


def sur(w, p, islem, yol, ek='-', iz=None):
    kod, c = K.kos(w, 'ext', p, islem, yol, ek, *([iz] if iz else []))
    return kod, c.splitlines()


def coz(b):
    """İz dosyası -> FLUSH aralıkları. Her aralık (konum, veri) listesidir."""
    i, aralik = 0, [[]]
    while i < len(b):
        konum, n = struct.unpack_from('<II', b, i)
        if n:
            aralik[-1].append((konum, b[i+8:i+8+n]))
        else:
            aralik.append([])
        i += 8+n
    return aralik


# Ad ile hedefi arasında ya da bloğun iki sahibi arasında kalan her bozukluk veri kaybıdır.
# Sahipsiz inode, fazla ayrılmış bit ve sayaç farkı yalnız yer kaybettirir, e2fsck onları toplar.
AGIR = re.compile(r'deleted/unused inode|multiply-claimed|illegal block|corrupted|invalid inode|'
                  r'has an incorrect filetype|Missing|duplicate|Block bitmap differences:[^\n]* \+|'
                  r'Inode bitmap differences:[^\n]* \+|is a zero-length directory|bad', re.I)


@K.sinama
def ext_kesinti(w):
    """F5: yazımlar FLUSH aralığında karışsa ve kaybolsa da hiçbir ad boş ya da paylaşılan hedefe işaret etmez."""
    r = random.Random(330)
    veri, uzun = w/'veri', w/'uzun'
    veri.write_bytes(bytes(r.randrange(256) for _ in range(3000)))
    uzun.write_bytes(bytes(r.randrange(256) for _ in range(20000)))
    tohum = ['mkdir b', f'write {uzun} eski', f'write {uzun} sil', 'mkdir b/c', f'write {veri} b/x']
    isler = [('md', '/d', '-'), ('wr', '/yeni', uzun), ('wr', '/eski', veri), ('rm', '/sil', '-'), ('rd', '/b/c', '-'),
             ('ln', '/bag', 'x'*100), ('mv', '/sil', '/b/tasindi'), ('mv', '/b/c', '/c2')]
    toplam, yazim, flush = 0, 0, 0
    for blok in (1024, 4096):
        ilk = imaj(w, f'k{blok}.img', blok=blok, boy=4096 if blok == 1024 else 1024, tohum=tohum)
        temiz(ilk)
        for islem, yol, ek in isler:
            p, iz = w/'is.img', w/'iz'
            shutil.copy(ilk, p)
            kod, c = sur(w, p, islem, yol, ek, iz)
            assert kod == 0, (islem, yol, c)
            temiz(p)
            aralik = coz(iz.read_bytes())
            yazim += sum(map(len, aralik))
            flush += len(aralik)-1
            for deneme in range(24):
                n = r.randrange(len(aralik)-1)
                b = bytearray(ilk.read_bytes())
                son = [x for x in aralik[n] if r.random() < (.3, .5, .8)[deneme % 3]]
                r.shuffle(son)
                for konum, v in [x for a in aralik[:n] for x in a]+son:
                    b[konum:konum+len(v)] = v
                p.write_bytes(b)
                kod, c = e2fsck(p)
                assert not AGIR.search(c), ('ext kesinti', blok, islem, yol, n, AGIR.search(c)[0], c[-500:])
                # Yarıda kalan işin adı KEMGU içinden de okunabilir ya da yoktur.
                ad = ek if islem == 'mv' else yol
                kod, c = sur(w, p, 'ls' if islem == 'md' else 'bul', ad)
                assert kod == 0 or c == ['HATA bulunamadi'], ('ext yarım ad', blok, islem, c)
                toplam += 1
    print(f'  ext kesinti={toplam} yazım={yazim} FLUSH={flush}', flush=True)


def zaman(p, yol):
    c = debugfs(p, f'stat {yol}').decode(errors='replace')
    return {a: int(x, 16) for a, x in re.findall(r'(atime|mtime|ctime): 0x([0-9a-f]{8})', c)}


@K.sinama
def ext_zaman(w):
    """F3: oluşturma, yazma, taşıma ve silme zamanları yazılır. Değişmeyen dosyanın zamanı korunur."""
    veri = w/'veri'
    veri.write_bytes(b'kisa')
    hepsi = {'atime': SAAT, 'mtime': SAAT, 'ctime': SAAT}
    for inode in (128, 256):
        t = [f'write {veri} eski', f'write {veri} dur', 'mkdir b', 'mkdir k', f'write {veri} b/git', f'write {veri} b/sil', f'ln b/sil b/es']
        for ad in ('eski', 'dur', 'b', 'k', 'b/git', 'b/sil', '/'):
            t += [f'sif {ad} {a}time @{ESKI}' for a in 'amc']
        # Linux ileri bir tarihi ek alandaki çağ bitleriyle yazar.
        t += ['sif b/sil links_count 2'] + (['sif eski mtime_extra 0x3', 'sif eski ctime_extra 0x3'] if inode == 256 else [])
        ilk = imaj(w, 'z.img', inode=inode, tohum=t)
        temiz(ilk)
        for a in ('atime', 'mtime', 'ctime'):
            assert zaman(ilk, 'dur')[a] == ESKI, zaman(ilk, 'dur')
        for islem, yol, ek in (('wr', '/yeni', veri), ('md', '/d', '-'), ('md', '/k/ic', '-'), ('wr', '/eski', veri), ('ln', '/bag', 'dur'),
                               ('mv', '/b/git', '/geldi'), ('rm', '/b/sil', '-')):
            kod, c = sur(w, ilk, islem, yol, ek)
            assert kod == 0, (islem, c)
        temiz(ilk)
        for ad in ('yeni', 'd', 'bag'):
            assert zaman(ilk, ad) == hepsi, ('ext zaman yeni', inode, ad, zaman(ilk, ad))
        for ad in ('eski', 'b', 'k', '/'):
            assert zaman(ilk, ad) == {**hepsi, 'atime': ESKI}, ('ext zaman içerik', inode, ad, zaman(ilk, ad))
        for ad in ('geldi', 'b/es'):
            assert zaman(ilk, ad) == {'atime': ESKI, 'mtime': ESKI, 'ctime': SAAT}, ('ext zaman nitelik', inode, ad, zaman(ilk, ad))
        assert zaman(ilk, 'dur') == dict.fromkeys(hepsi, ESKI), ('ext zaman dokunulmayan', inode)
        if inode == 256:
            c = debugfs(ilk, 'stat eski').decode(errors='replace')
            ek = re.findall(r'(?:mtime|ctime): 0x[0-9a-f]{8}:([0-9a-f]{8})', c)
            assert ek == ['00000000']*2, ('ext çağ bitleri', ek)


@K.sinama
def ext_ad(w):
    """F4: UTF-8 olmayan ad dizinin geri kalanını etkilemez, başka adla eşleşmez."""
    veri = w/'veri'
    veri.write_bytes(b'iyi')
    p = imaj(w, 'a.img', tohum=[f'write {veri} iyi.txt', f'write {veri} cafX.txt', f'write {veri} ağaç.txt'])
    b = p.read_bytes()
    assert b.count(b'cafX.txt') == 1
    p.write_bytes(b.replace(b'cafX.txt', b'caf\xe9.txt'))
    temiz(p)
    kod, c = sur(w, p, 'ls', '/')
    assert kod == 0 and sorted(c) == sorted(['.', '..', 'lost+found', 'iyi.txt', 'caf\ufffd.txt', 'ağaç.txt']), ('ext ad liste', c)
    for islem, yol, ek in (('bul', '/iyi.txt', '-'), ('bul', '/ağaç.txt', '-'), ('wr', '/yeni', veri), ('wr', '/iyi.txt', veri),
                           ('rm', '/iyi.txt', '-'), ('md', '/çanta', '-'), ('mv', '/ağaç.txt', '/çanta/ağ.txt')):
        kod, c = sur(w, p, islem, yol, ek)
        assert kod == 0, ('ext ad komşu', islem, yol, c)
    kod, c = sur(w, p, 'bul', '/caf\ufffd.txt')
    assert c == ['HATA bulunamadi'], ('ext ad gösterim', c)
    temiz(p)
    # Aynı baytlarla aranan dosya bulunur ve silinir.
    kod, c = sur(w, p, 'rm', '/caf\udce9.txt')
    assert kod == 0, ('ext ad ham', c)
    temiz(p)


def dizin_boyu(p, ad, boy, sektor, ayni):
    """Dizinin boyunu ve i_blocks alanını değiştirir, bütün işaretçileri ilk bloğa bağlar."""
    c = debugfs(p, f'imap {ad}', f'blocks {ad}').decode()
    blok, ofs = re.search(r'located at block (\d+), offset (0x[0-9a-f]+)', c).groups()
    b = bytearray(p.read_bytes())
    i = int(blok)*4096+int(ofs, 16)
    ilk, = struct.unpack_from('<I', b, i+40)
    struct.pack_into('<I', b, i+4, boy)
    struct.pack_into('<I', b, i+28, sektor)
    if ayni:
        tablo = len(b)//4096-3
        b[(tablo)*4096:(tablo+1)*4096] = struct.pack('<I', ilk)*1024
        b[(tablo+1)*4096:(tablo+2)*4096] = struct.pack('<I', tablo)*1024
        struct.pack_into('<15I', b, i+40, *[ilk]*12, tablo, tablo+1, 0)
    p.write_bytes(b)


@K.sinama
def ext_dizin(w):
    """F8: dizin boyu i_blocks, bölüm ve 16 MiB listeyle sınırlıdır. Gerçek büyük dizin açılır."""
    veri = w/'veri'
    veri.write_bytes(b'')
    ilk = imaj(w, 'd0.img', blok=4096, boy=1024, tohum=['mkdir d', *(f'write {veri} d/dosya{i:03d}' for i in range(100))])
    temiz(ilk)
    p = w/'d.img'
    for boy, sektor in ((64 << 20, 8), (64 << 20, 131072), (8192, 8), (2047 << 20, 1 << 30)):
        shutil.copy(ilk, p)
        dizin_boyu(p, 'd', boy, sektor, True)
        for islem, yol in (('ls', '/d'), ('bul', '/d/yok'), ('wr', '/d/yeni'), ('rd', '/d')):
            kod, c = K.kos(w, 'ext', p, islem, yol, veri, sure=20)
            assert c == 'HATA ext2 dizin boyu\n', ('ext dizin sınırı', boy, sektor, islem, c[:200])
    # 64 MiB bölümde i_blocks tutarlı, liste sınırının iki yanı. Arama sınırın üstünde de sürer.
    buyuk = imaj(w, 'b0.img', blok=4096, boy=16384, tohum=['mkdir d', f'write {veri} d/a'])
    for boy, bek in ((16 << 20, 0), ((16 << 20)+4096, 1)):
        shutil.copy(buyuk, p)
        dizin_boyu(p, 'd', boy, boy//512+64, True)
        kod, c = sur(w, p, 'ls', '/d')
        assert (kod, c[-1:]) == (bek, ['HATA ext2 dizin liste siniri'] if bek else c[-1:]), ('ext liste sınırı', boy, c[-2:])
        kod, c = sur(w, p, 'bul', '/d/a')
        assert kod == 0, ('ext arama', boy, c)


@K.sinama
def ext_yer(w):
    """Dizin okurken silme: kalan girdilerin yeri değişmez, sıra hep artar."""
    veri = w/'veri'
    veri.write_bytes(b'')
    p = imaj(w, 'y.img', tohum=['mkdir d', *(f'write {veri} d/dosya{i:03d}' for i in range(90))])

    def yerler():
        kod, c = sur(w, p, 'yer', '/d')
        assert kod == 0, c
        return {ad: int(n) for ad, n in (s.rsplit(' ', 1) for s in c)}
    once = yerler()
    assert len(once) == 92 and list(once.values()) == sorted(set(once.values()))
    for i in (1, 2, 40, 41, 89):
        assert sur(w, p, 'rm', f'/d/dosya{i:03d}')[0] == 0
        del once[f'dosya{i:03d}']
        assert yerler() == once, ('ext girdi yeri', i)
    temiz(p)


Y, D, B = 'drivers/fs/ext2_yaz.kem', 'drivers/fs/ext2_dizin.kem', 'drivers/fs/ext2_bicim.kem'
SON = '''                eğer yer.blok==0 { ext2_yama_asama(&değişken t,d.blok,EXT2_YAMA_DIZIN); }
                ver ext2_dosya_yayinla('''
K.boz('ext_kesinti', Y, SON, SON.replace('ext2_dosya_yayinla', 'ext2_yayinla'))
K.boz('ext_kesinti', Y, '        ext2_yama_asama(t,y.blok,EXT2_YAMA_DIZIN);\n', '')
K.boz('ext_kesinti', Y, '        yaz_le32(b,yer.ofs,0);\n        ext2_yama_asama(t,yer.blok,EXT2_YAMA_VERI);\n',
      '        yaz_le32(b,yer.ofs,0);\n        ext2_yama_asama(t,yer.blok,EXT2_YAMA_KAYNAK);\n')
K.boz('ext_kesinti', 'drivers/fs/ext2_degisim.kem', 'eğer gecis[i]!=eski { yeni_bit=doğru; }', '')
K.boz('ext_zaman', Y, '            ext2_zaman_yaz(t.s,b,ofs,zaman,doğru);\n', '')
K.boz('ext_zaman', Y, '                ext2_zaman_yaz(s,d.b,d.ofs,zaman,doğru);\n', '')
K.boz('ext_zaman', Y, 'ext2_zaman_yaz(t.s,i.b,i.ofs,zaman,yanlış);', 'ext2_zaman_yaz(t.s,i.b,i.ofs,zaman,doğru);')
K.boz('ext_zaman', Y, '        eğer ek>=12 { yaz_le32(b,ofs+136,0); }\n', '')
K.boz('ext_ad', B, 'eğer ascii veya dizi_boyut(hedef)>0 {', 'eğer ascii {')
K.boz('ext_ad', B, 'ad:utf8_kodla(utf8_bayt_coz(b,ofs+8,n))', 'ad:"?"')
K.boz('ext_dizin', D, ' veya dugum.boyut/512>dugum.sektor_sayisi', '')
K.boz('ext_dizin', D, '        veya dugum.boyut/boy>s.blok_sayisi {', ' {')
K.boz('ext_yer', D, 'g.sonraki=(ofs olarak tam32)+bas;', 'g.sonraki=dizi_boyut(xs);')
K.boz('ext_dizin', D, 'dugum.boyut>EXT2_LISTE_SINIRI', 'yanlış')
