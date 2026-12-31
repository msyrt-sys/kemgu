"""Dalga 281. Gerçek masaüstü olayları ve konuk kapandıktan sonra disk kâhini."""
from pathlib import Path
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, 'tests/masa261')
from masa import ALT_F4, END, ENTER, ESC, HOME, KAYNAK, bekle, ctrl, degis, eklenti, m, oku, olaylar, kare_kodu, eslik, screendump

import oturum104 as kur

AD = 'İğde ağacı ve çiçekleri üzerine uzun bir çalışma.txt'
UZUN = 'İstanbul-' + 'güneşli-çığ-'*10 + 'son.txt'
DIS = {UZUN: bytes(range(256))*17, 'boş.txt': b''}
SET = {'z.txt': b'z', 'a.txt': b'Ankara', 'aa.txt': bytes(range(256)), AD: 'gün ışığı'.encode()}
ADET = 2000
BUYUK = {f'F{i:04}.TXT': b'' for i in range(ADET)}
VERI = {'liste': BUYUK, 'set': SET, 'out': {}, 'dup': {'aa.txt': b'eski'}, 'cop': {'iki.txt': b'iki', 'bir.txt': b'bir'},
        'bos': {}, 'hedef': {}, 'al': {}, 'gel': {}, 'dur': {}}
ALT, UST, SIL = 336, 328, 339  # Set 1, Dalga 254
TUM = ctrl('a')
TAM = 'kag_esit(d.ileti,"İşlem tamamlandı") ve t.kutu.tur==0'
CAKIS = 'kag_esit(d.ileti,"Hedef zaten var") ve t.kutu.tur==KUTU_HATA'


def senaryolar():
    yield 'ac', ['@/ev/set'], 'd.kurulu ve dizi_boyut(d.girdiler)==4 ve d.sec<0'
    yield 'secimsiz', [63], 'd.sec<0 ve t.kutu.tur==KUTU_HATA'
    yield 'ilk', [ESC, HOME], 'd.sec==0 ve kag_esit(dizi_al(d.girdiler,0).ad,"z.txt")'
    yield 'ileri', [(ALT, 1)], 'd.capa==0 ve d.sec==1'
    yield 'genislet', [(END, 1)], 'd.capa==0 ve d.sec==3'
    yield 'daralt', [(UST, 1)], 'd.capa==0 ve d.sec==2'
    yield 'vazgec', [ESC], 'd.capa<0 ve d.sec==2'
    yield 'ters', [END, (HOME, 1)], 'd.capa==3 ve d.sec==0'
    yield 'pano_ret', [ctrl('c')], 't.kutu.tur==KUTU_HATA ve pano_dosya.bolge==0'
    yield 'tum', [ESC, TUM], 'd.capa==0 ve d.sec==3'
    yield 'istem', [63, '/ev/out'], 'd.islem==63 ve kag_esit(satir_metni(t.duzen),"/ev/out")'
    yield 'iptal', [ESC], 'd.islem==0 ve kag_esit(d.ileti,"İşlem iptal edildi") ve sis_bilgi("/ev/out/a.txt",is)== -2'
    yield 'yok', [63, '/ev/yok', ENTER], 't.kutu.tur==KUTU_HATA ve kag_esit(d.ileti,"Hedef klasör bulunamadı")'
    yield 'on_kontrol', [ESC, 64, '/ev/dup', ENTER], CAKIS+' ve sis_bilgi("/ev/dup/z.txt",is)== -2'
    yield 'kopya', [ESC, 63, '/ev/out', ENTER], TAM+' ve dizi_boyut(d.girdiler)==4'
    yield 'tekrar', [TUM, 63, '/ev/out', ENTER], CAKIS
    yield 'tek_cakis', [ESC, HOME, 64, 'a.txt', ENTER], CAKIS
    yield 'pano', [ESC, HOME, ctrl('c')], 'kag_esit(pano_dosya.yol,"/ev/set/z.txt")'
    yield 'yapistir', [ALT_F4, '@/ev/bos', ctrl('v')], TAM+' ve dizi_boyut(d.girdiler)==1'
    yield 'pano_cakis', [ctrl('v')], CAKIS
    yield 'ad_degistir', [ESC, HOME, 64, 'çığ.txt', ENTER], TAM+' ve sis_bilgi("/ev/bos/z.txt",is)== -2'
    yield 'tasi', [ALT_F4, '@/ev/out', END, (HOME, 1), 64, '/ev/hedef', ENTER], TAM+' ve dizi_boyut(d.girdiler)==0'
    yield 'bos', [HOME], 'd.sec<0 ve kag_esit(d.ileti,"Dizin boş")'
    yield 'sil_onay', [ALT_F4, '@/ev/cop', TUM, SIL], 'd.islem==339 ve t.kutu.tur==KUTU_ONAY'
    yield 'sil_iptal', ['h'], 'd.islem==0 ve dizi_boyut(d.girdiler)==2 ve sis_bilgi("/ev/cop/iki.txt",is)==0'
    yield 'cope', [SIL, 'e'], 'kag_esit(d.ileti,"Çöpe taşındı") ve dizi_boyut(d.girdiler)==0'
    yield 'cop', [65], 'd.cop ve dizi_boyut(d.girdiler)==2'
    yield 'bosalt_iptal', [67, ESC], 'd.islem==0 ve dizi_boyut(d.girdiler)==2'
    yield 'geri', [HOME, ctrl('z')], 'kag_esit(d.ileti,"Geri alındı") ve dizi_boyut(d.girdiler)==1'
    yield 'geri_f8', [HOME, 66], 'kag_esit(d.ileti,"Geri alındı") ve dizi_boyut(d.girdiler)==0'
    yield 'geri_donus', [65], 'değil d.cop ve dizi_boyut(d.girdiler)==2'
    yield 'arama', [ALT_F4, '@/ev/set', ctrl('f')], 't.tur==MENU_ARAMA ve kag_esit(t.arama.yol,"/ev/set")'
    yield 'ad_bul', [ctrl('f'), 'çiçek', ENTER], f'dizi_boyut(t.arama.sonuc)==1 ve kag_esit(dizi_al(t.arama.sonuc,0).yol,"/ev/set/{AD}")'
    yield 'bulunamadi', [ctrl('f'), 'yok', ENTER], 'kag_esit(t.arama.ileti,"0 sonuç")'
    yield 'icerik', [60, 'ankara', ENTER], 't.arama.icerik ve dizi_boyut(t.arama.sonuc)==1 ve kag_esit(dizi_al(t.arama.sonuc,0).yol,"/ev/set/a.txt")'
    yield 'arama_iptal', [ctrl('f'), 'abc', ESC], 't.arama.duzen==0 ve kag_esit(t.arama.sorgu,"ankara")'
    yield 'sirala', [ALT_F4, TUM, ctrl('s')], 'd.sec<0 ve d.capa<0 ve '+' ve '.join(
        f'kag_esit(dizi_al(d.girdiler,{i}).ad,"{a}")' for i, a in enumerate(sorted(SET)))
    yield 'sirali_ilk', [HOME], 'kag_esit(dizi_al(d.girdiler,d.sec).ad,"a.txt")'
    yield 'sirali_son', [END], f'kag_esit(dizi_al(d.girdiler,d.sec).ad,"{AD}")'
    yield 'sirali_ters', [(HOME, 1)], 'd.sec==0 ve d.capa==3'

    yield 'fat_ext_kopya', [ALT_F4, '@/ev/set', TUM, 63, '/mnt/y/al', ENTER], TAM+' ve dizi_boyut(d.girdiler)==4'
    yield 'ext_fat_kopya', [ALT_F4, '@/mnt/y/ver', TUM, 63, '/ev/al', ENTER], TAM+' ve dizi_boyut(d.girdiler)==2'
    yield 'ext_fat_tasi', [TUM, 64, '/ev/gel', ENTER], TAM+' ve dizi_boyut(d.girdiler)==0'
    yield 'fat_ext_tasi', [ALT_F4, '@/ev/hedef', TUM, 64, '/mnt/y/git', ENTER], TAM+' ve dizi_boyut(d.girdiler)==0'

    yield 'salt_yaz', [ALT_F4, '@/ev/set', HOME, 63, '/mnt/r/yeni', ENTER], RET_SALT
    yield 'salt_tasi', [ESC, 64, '/mnt/r/yeni', ENTER], RET_SALT+' ve sis_bilgi("/ev/set/z.txt",is)==0'
    yield 'dolu', [ESC, 63, '/mnt/d/yeni', ENTER], RET_DOLU+' ve sis_bilgi("/mnt/d/yeni",is)== -2'
    yield 'dolu_tasi', [ESC, 64, '/mnt/d/yeni', ENTER], RET_DOLU+' ve sis_bilgi("/ev/set/z.txt",is)==0'
    yield 'salt_kaynak', [ALT_F4, '@/mnt/r/ver', TUM, 64, '/ev/out', ENTER], RET_SALT+' ve dizi_boyut(d.girdiler)==2'
    yield 'toparlan', [ESC, HOME, 63, '/mnt/y/deneme', ENTER], TAM

    yield 'd2000_ac', [ALT_F4, '@/ev/liste'], f'dizi_boyut(d.girdiler)=={ADET} ve d.ust==0'
    yield 'd2000_son', [END], f'd.sec=={ADET-1} ve d.ust+dosya_gorunur(&t)=={ADET} ve kag_esit(dizi_al(d.girdiler,d.sec).ad,"{list(BUYUK)[-1]}")'
    yield 'd2000_yukari', [329], f'd.sec=={ADET-1}-dosya_gorunur(&t) ve d.ust==d.sec'
    yield 'd2000_asagi', [337], f'd.sec=={ADET-1} ve d.ust+dosya_gorunur(&t)=={ADET}'
    yield 'd2000_bas', [HOME], 'd.sec==0 ve d.ust==0 ve kag_esit(dizi_al(d.girdiler,0).ad,"F0000.TXT")'

    yield 'baslamadan', [ALT_F4, '@/ev/set', TUM, 64, '/ev/dur', ENTER], 't.kutu.tur==0 ve kag_esit(d.ileti,"İşlem iptal edildi") ve dizi_boyut(d.girdiler)==4'
    yield 'ilerleme', [TUM, 63, '/ev/dur', ENTER], 't.kutu.tur==0 ve kag_esit(d.ileti,"İşlem iptal edildi. Biten 1") ve dizi_boyut(d.girdiler)==4'
    yield 'devam', [HOME, ALT, 63, '/ev/dur/b.txt', ENTER], TAM


RET_SALT = 't.kutu.tur==KUTU_HATA ve kag_esit(d.ileti,"Bölüm salt okunur")'
RET_DOLU = 't.kutu.tur==KUTU_HATA ve kag_esit(d.ileti,"Disk dolu")'


def bosluk(p):
    # ext2 süper blokta s_free_blocks_count ve s_free_inodes_count.
    with p.open('rb') as f:
        f.seek(1024+12)
        return struct.unpack('<II', f.read(8))


def doldur(w):
    p = w/'d.img'
    with p.open('wb') as f:
        f.truncate(64*1024**2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-O', '^dir_index', '-b', '4096', p, '1024'], check=True)
    # 12 doğrudan, geri kalan için tek dolaylı tabloya bir blok.
    n = bosluk(p)[0]-1
    assert 12 < n <= 12+4096//4
    (w/'dolgu').write_bytes(b'x'*(n*4096))
    subprocess.run(['debugfs', '-w', '-R', 'write dolgu /dolgu', p], cwd=w, check=True)
    assert bosluk(p)[0] == 0
    return p


def ext_kur(w):
    kok = w/'kok'
    for dizin in ('al', 'ver', 'git'):
        (kok/dizin).mkdir(parents=True)
    for ad, veri in DIS.items():
        (kok/'ver'/ad).write_bytes(veri)
    p = w/'y.img'
    with p.open('wb') as f:
        f.truncate(64*1024**2)
    subprocess.run(['mke2fs', '-q', '-F', '-t', 'ext2', '-O', '^dir_index', '-b', '4096', '-d', kok, p], check=True)
    return p


def ext_denetle(w, bolum):
    p = w/'son.img'
    p.write_bytes(bolum.read())
    subprocess.run(['e2fsck', '-fn', p], check=True)
    kok = w/'son'
    kok.mkdir()
    subprocess.run(['debugfs', '-R', 'rdump / son', p], cwd=w, check=True)
    ext_icerik(kok)
    print('EXT281 tamam')


def ext_icerik(kok):
    assert {a.name for a in kok.iterdir()} == {'al', 'git', 'ver', 'lost+found', 'deneme'}
    assert (kok/'deneme').read_bytes() == DIS['boş.txt']
    for klasor, dosyalar in {'al': SET, 'git': SET, 'ver': {}}.items():
        assert {a.name: a.read_bytes() for a in (kok/klasor).iterdir()} == dosyalar, klasor


KARE = ('istem', 'ad_bul', 'icerik', 'sirala', 'fat_ext_kopya', 'salt_yaz', 'd2000_son', 'ilerleme')


def kaynak(s, dizi):
    # Yalnız beklemeyi uzat. Esc olayının kodu ve basma durumu
    # konaktan gelen gerçek virtio klavye paketinden okunur.
    s = degis(s, 'sis_terminal_olay(a.is,0)', 'bekle281(a)')
    s += """
işlev bekle261(olay: tam64) {
    iken doğru {
        eğer sis_terminal_olay(olay,500)<0 { ver; }
        eğer sis_alan(olay,0)==1 ve sis_alan(olay,3)==1 ve sis_alan(olay,1)==28 { ver; }
    }
}
işlev bekle281(a: MasaDosyaIslem) -> tam64 {
    eğer kag_esit(a.hedef,"/ev/dur") ve ((a.kip==64 ve a.denetle ve a.biten==0) veya
            (a.kip==63 ve değil a.denetle ve a.biten==1)) {
        kag_satir(metin_birlestir("SAY281 ",tam_metin(a.biten olarak tam64)));
        iken doğru {
            değişken r: tam64=sis_terminal_olay(a.is,500);
            eğer r<0 veya (sis_alan(a.is,0)==1 ve sis_alan(a.is,3)==1) { ver r; }
        }
    }
    ver sis_terminal_olay(a.is,0);
}
"""
    olay, kontrol = [], []
    for ad, adimlar, kosul in dizi:
        ilk = len(olay)
        for a in adimlar:
            if isinstance(a, str) and a.startswith('@'):
                olay.append(f'ac135=MENU_DOSYALAR; cwd281="{a[1:]}";')
            else:
                olay.extend(olaylar(a))
        olay[ilk] = 'masa_profil_saat(); '+olay[ilk]
        kare = kare_kodu(ad) if ad in KARE else ''
        kontrol.append(f'{len(olay)}=>{{ masa_profil_saat(); eğer {kosul} {{ kag_satir("OK281 {ad}"); }} '
                       f'değilse {{ kag_satir("RET281 {ad}"); kag_satir(d.ileti); kag_satir(t.arama.ileti); }} {kare} }}')
    yer = 'değişken son_girdi: tam64=sis_tik();'
    s = degis(s, yer, yer+' değişken sira135: tam64=0; bildirimler=0;')
    s = degis(s, 'eğer m.giris>0 {', 'm.giris=0; eğer m.giris>0 {')
    s = degis(s, 'eğer sis_tik()>=sonraki {', 'eğer yanlış {')
    ac = oku(Path('tests/qemu/cizim135.kem.in'))
    ac = degis(ac[ac.index('            eğer ac135!=0'):], 'ac135,"/ev/is"', 'ac135,cwd281')
    giris = '''
        değilse {
            // İlk otomatik açılıştan kabuğa dön. Bağlar hazırken yeniden başlat.
            eğer sira135==0 ve sis_bilgi("/mnt/y/al",is)!=0 { kag_satir("BAGLA281"); ver 0; }
            değişken t: MasaTerminal=dizi_al(oturumlar,m.odak-1);
            değişken d: MasaDosya=t.dosya;
            eşleş sira135 { KONTROL _=>{} }
            eğer sira135==SON { kag_satir("BITTI281"); ver 0; }
            değişken ac135: tam32=0;
            değişken yol135: metin="";
            değişken cwd281: metin="";
            değişken j281: tam64=0;
            iken j281<7 { term_sayi_koy(olay,j281,0); j281=j281+1; }
            eşleş sira135 { OLAY _=>{ver 81;} }
'''.replace('SON', str(len(olay))).replace('KONTROL', '\n'.join(kontrol)).replace(
        'OLAY', '\n'.join(f'{i}=>{{ {kod} }}' for i, kod in enumerate(olay)))
    return degis(s, 'değilse { r=sis_terminal_olay(olay,ms); }', giris+ac)


def kisa_adlar(fat):
    # Her iki yuvalık LFN + kısa ad çiftinin yerine iki gerçek 8.3
    # kaydı koy. (2000+2)*32 bayt = 126 sektör, ARM sınırı 128.
    from dalga12_fat import Fat
    f = Fat(fat.read_bytes())
    k = f.directory(f.root)['LISTE'][0]
    kayit = bytearray(f.chain(k))
    assert len(kayit) == ((ADET+3)*32+511)//512*512
    with fat.open('r+b') as out:
        for i, ad in enumerate(BUYUK):
            giris = kayit[96:128]
            assert giris[11] == 32 and not any(giris[26:])
            giris[:11] = (ad[:-4].ljust(8)+'TXT').encode('ascii')
            kayit[(i+2)*32:(i+3)*32] = giris
        # surec_imaj.zincir bu dizine ardışık kümeler ayırır.
        out.seek((f.first+k-2)*512)
        out.write(kayit)
    assert set(Fat(fat.read_bytes()).get('/LISTE')) == set(BUYUK) | {'.', '..'}
    subprocess.run(['fsck.fat', '-n', fat], check=True)


def denetle(fat):
    fat.verify_info()
    for dizin, dosyalar in {**VERI, 'bos': {'çığ.txt': SET['z.txt']}, 'al': DIS, 'gel': DIS, '.cop': {},
                            'dur': {'z.txt': SET['z.txt'], 'b.txt': SET['a.txt']}}.items():
        kok = '/'+(dizin.upper() if dizin in VERI else dizin)
        girdiler = fat.get(kok)
        adlar = set(girdiler) - {'.', '..'}
        assert adlar == dosyalar.keys(), (kok, adlar ^ dosyalar.keys())
        for ad, veri in dosyalar.items():
            kume, boy, diz = girdiler[ad]
            assert not diz and boy == len(veri), (kok, ad)
            assert (fat.chain(kume)[:boy] if kume else b'') == veri, (kok, ad)


def kos(w, s, olc=False):
    dizi = list(senaryolar())
    adlar = [a for a, _, _ in dizi]
    assert len(set(adlar)) == len(dizi) == 58
    p = w/'masaustu.kem'
    p.write_text(kaynak(s, dizi), encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=True)
    veri = {**VERI, 'ayarlar': {'sistem.cfg': b'ekran=1280x800\n'}, 'bin': {'masaustu.elf': elf.read_bytes()}}
    # Dalga 104 ile aynı ESP. Boş bir veri bölümünde ek dizinlere yer var.
    from dalga12_imaj import FAT_LEN, SECTOR
    disk, fat, esp_dosya = w/'disk.img', w/'veri.fat', w/'esp.fat'
    ham = w/'efi.img'
    kur.hazirla_uefi(ham, kur.efi_stub_derle(w), Path('build/kem_os.elf'),
                     tani_ayar=b'cekirdek_yuvasi=otomatik\n')
    esp_dosya.write_bytes(kur.bolum(ham))
    with fat.open('wb') as f:
        f.truncate(FAT_LEN*SECTOR)
    subprocess.run(['mkfs.fat', '-F', '32', '-s', '1', fat], check=True)
    veri['sistem'] = {'kullanicilar': kur.kayit('yon', 0, 0, 'deneme43')}
    veri['liste'] = dict(list(BUYUK.items())[::2])
    kur.dosyali_fat(fat, veri, bos_taban=bytearray(fat.read_bytes()))
    kisa_adlar(fat)
    y = ext_kur(w)
    dolu = doldur(w)
    esp, _, yaz, salt, dar = kur.gpt(disk, [(esp_dosya, 0, kur.ESP), (fat, 0, kur.DATA),
                                 (y, 0, kur.DATA), (y, 0, kur.DATA), (dolu, 0, kur.DATA)])
    kur.kurulu_esp(esp)
    ek, say = eklenti(w, adlar) if olc else ([], None)
    with m.kabuk_ac(w/'q', Path('build/kem_os.img').resolve(), True, disk=disk,
                    ek=(*m.EK, '-no-reboot', *ek)) as (c, q, _):
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        try:
            m.yonetici_giris(c)
            assert b'BAGLA281' in c.bekle(kur.ISTEM)
            c.komut('bagla ext2-rw virtio0p3 /mnt/y', b'')
            c.komut('bagla ext2 virtio0p4 /mnt/r', b'')
            c.komut('bagla ext2-rw virtio0p5 /mnt/d', b'')
            c.yaz(b'baslat masaustu oturum\n')
            tablet = m.Tablet(w, c, q, Path('build/kem_os.img'))
            def gor(isaret):
                bekle(isaret, c.seri.read_bytes, lambda x: isaret.encode()+b'\n' in x,
                      sure=20, surec=c.surec)
                gen, yuk, rgb = screendump(q.f, w/'kare.ppm', q.response)
                assert (gen, yuk) == (1280, 800)
                return rgb

            def karsilastir(ad):
                ilk = gor('KARE261 '+ad)
                if ad == 'istem':
                    m.hucre(tablet, *m.gorunum139.istem(), 'Hedef klasör: /ev/out', arka=m.gorunum139.ALT, sure=3)
                tablet.vurus('ret')
                eslik(ad, ilk, gor('TAM261 '+ad))
                tablet.vurus('ret')
                print('RGB281', ad)

            for ad in KARE[:-1]:
                karsilastir(ad)
            for i in (0, 1):
                isaret = f'SAY281 {i}'.encode()+b'\n'
                bekle(str(i), c.seri.read_bytes, lambda x: isaret in x or b'BITTI281' in x,
                      sure=25, surec=c.surec)
                assert isaret in c.seri.read_bytes(), isaret
                m.hucre(tablet, 0, 0, f'{i}/4  Esc İptal', on=m.gorunum139.BEYAZ, arka=m.gorunum139.SECIM, sure=3)
                tablet.vurus('esc')
            karsilastir(KARE[-1])
            b = c.bekle(kur.ISTEM)
        finally:
            print(c.seri.read_bytes()[-2200:].decode('utf-8', errors='replace'))
    assert c.seri.read_bytes().count(b'[1] BOOT OK') == 1
    assert b.count(b'BITTI281\n') == 1
    sonuc = re.findall(r'(OK|RET)281 (\w+)\n', b.decode())
    assert [a for _, a in sonuc] == adlar
    if olc:
        for ad, (n, agir) in zip(adlar, say(), strict=True):
            print('IS281', n, ad, agir, flush=True)
    hata = [a for durum, a in sonuc if durum != 'OK']
    print('DOSYA281', len(adlar)-len(hata), '/', len(adlar), hata)
    fs = m.veri_fat(disk)
    denetle(fs)
    fat.write_bytes(fs.data)
    subprocess.run(['fsck.fat', '-n', fat], check=True)
    print('FAT281 tamam')
    ext_denetle(w, yaz)
    assert salt.read() == y.read_bytes(), 'salt bölüm değişti'
    son = w/'dar.img'
    son.write_bytes(dar.read())
    assert bosluk(son) == bosluk(dolu)
    subprocess.run(['e2fsck', '-fn', son], check=True)
    (w/'dar').mkdir()
    subprocess.run(['debugfs', '-R', 'rdump / dar', son], cwd=w, check=True)
    assert {a.name for a in (w/'dar').iterdir()} == {'lost+found', 'dolgu'}
    assert (w/'dar/dolgu').read_bytes() == (w/'dolgu').read_bytes()
    print('ORTAM281 salt ve dolu tamam')
    return hata


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='d281-') as td:
        ret = kos(Path(td).resolve(), oku(KAYNAK), '--olc' in sys.argv)
        if ret:
            raise AssertionError(ret)
