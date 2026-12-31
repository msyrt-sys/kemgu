"""Tek vCPU, sabit icount, sıfırdan FAT ve kullanıcı ELF'leri."""
from io import BytesIO
import os
from pathlib import Path
import re
from statistics import median
import subprocess
import tarfile
from tempfile import TemporaryDirectory

from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from arm_ramfb_kahin import kabuk_ac
from surec_elf import CODEGEN, derle

KOK = Path(__file__).parent
UYG = Path('test/kullanici')
VERI = (b'a' * 29 + b'#1\n') * 256
HATA = b'HATA metin okuma veya 4096 bayt satir siniri\n'
CIKTI = {
    'acilis': b'1:hedef\n', 'katla': '2:IŞIK\n'.encode(),
    'gecersiz': HATA, 'sinir': b'2:hedef\n', 'regex': b'1:hedef\n',
    'kisa': b'1:hedef\n', 'onar': b'1:abaaba\xffc\n', 'uzun': HATA, 'bos': b'1:hedef\n',
}
# Uygulama, yol, komut ortancası, her turda en çok istek ve öbek baytı.
# Disk bekleyen yollarda yoklama ve kesme maliyeti değişir.
TAVAN = {
    'duzenle': {
        'acilis': (7_500_000, 31, 82032), 'ac': (1_900_000, 22, 82032),
        'kaydet': (9_000_000, 119, 82032), 'liste': (38_000_000, 20, 82032),
        'kopya': (4_800_000, 49, 82032), 'tus': (180_000, 0, 82032),
        'renk': (1_030_000, 0, 82032), 'arsiv': (2_600_000, 28, 147664),
        'bozuk': (750_000, 11, 82032), 'indeks': (700_000, 0, 82032),
    },
    'bul': {
        'ara': (4_000_000, 22, 152816), 'katla': (950_000, 16, 152816),
        'gecersiz': (750_000, 11, 87184), 'sinir': (2_500_000, 22, 152816),
        'regex': (950_000, 16, 213296), 'kisa': (950_000, 16, 152816),
        'onar': (950_000, 16, 152816), 'uzun': (1_300_000, 17, 87184),
        'bos': (950_000, 16, 152816), 'tam': (2_500_000, 16, 152816),
    },
    'daha': {'sayfa': (95_000, 0, 90256)},
    'grep': {'desen': (40_000, 0, 82032)},
    'tarayici': {'css': (900_000, 0, 82032)},
    'goster': {'glif': (1_900_000, 0, 82032)},
}


def oku(p):
    return Path(p).read_text(encoding='utf-8')


def parca(yol, ad):
    s = oku(yol)
    bas = s.index('çıplak işlev ' + ad + '(')
    return s[bas:s.index('\n}', bas) + 2]


def programlar(w):
    ortak = '\n'.join((
        parca('runtime/kullanici/arm64/parcalar/masaustu.kem', 'masa_profil_saat'),
        parca('runtime/mimari/arm64/kem_gic_hw.kem', 'kz_cntfrq'),
        oku(KOK / 'ortak.kem.in'),
    ))
    elf, adres = {}, {}
    for ad in TAVAN:
        s = ''
        if ad != 'tarayici':
            s = oku(UYG / (ad + '.kem'))
            bas, giris, govde = s.partition('işlev kullanici_main(')
            assert giris and giris not in govde, ad
            s = bas + 'işlev asil(' + govde
        kaynak = w / (ad + '.kem')
        kaynak.write_text('\n'.join((s, oku(KOK / (ad + '.kem.in')), ortak)),
                          encoding='utf-8', newline='')
        hedef = kaynak.with_suffix('.elf')
        derle(CODEGEN, kaynak, hedef, arm=True)
        elf[hedef.name] = hedef.read_bytes()
        nm = subprocess.check_output(['llvm-nm', hedef], text=True)
        adres[ad] = int(re.search(r'^([0-9a-fA-F]+) b kem_bump$', nm, re.M)[1], 16)
    derle(CODEGEN, UYG / 'bul.kem', w / 'ara.elf', arm=True)
    return {'ara.elf': (w / 'ara.elf').read_bytes(), **elf}, adres


def girdi(elf):
    # ELF büyüdüğünde ilk boş küme başka bir FAT sektörüne kaymasın.
    kullanilan = sum((len(b) + 511) // 512 for b in elf.values())
    assert kullanilan < 768
    b = BytesIO()
    with tarfile.open(fileobj=b, mode='w', format=tarfile.USTAR_FORMAT) as a:
        for i in range(8):
            g = tarfile.TarInfo('dosya' + str(i))
            g.size = 512
            a.addfile(g, BytesIO(bytes([65 + i]) * 512))
    return {
        # D197 sonrası aynı dosya veya dizin ikinci kez disk isteği üretmeyebilir.
        # Bozma da iki ayrı soğuk yürüyüş yapar. Her dizinde tam 1000 ad var.
        **{ad: {f'f{i:03}': b'' for i in range(1000)} for ad in ('liste', 'iki', 'uc')},
        'veri': {
            't.txt': VERI, 'a.txt': VERI, 'k.txt': b'hedef\n',
            'kisa': b'hedef\n', 'bos': b'hedef\n', 'hatali': b'abc\0d', 'tr': 'İş\nIŞIK'.encode(),
            'sinir': b'z' * 4093 + b'\nhedef\n', 'nul': b'abc\0d', 'a.tar': b.getvalue(),
            'onar': b'abaaba\xffc', 'uzun': b'a' * 4097, 'tam': b'a' * 4096,
            # k.txt'yi acilis okur. Tek sektör önbellekte kaldığı için regex ayrı dosya ister.
            'regex': b'hedef\n',
        },
        'bin': {**elf, 'dolgu': bytes((768 - kullanilan) * 512)},
    }


def istekler(iz):
    # Konuk işaretleri arasındaki gerçek virtio tamamlamaları. ELF yükü dışarıda.
    say = None
    for s in oku(iz).splitlines():
        if 'pl011_write' in s and s.endswith(' reg DR'):
            c = int(s.split(' value ')[1].split()[0], 16)
            if c == ord('~'):
                assert say is None, s
                say = 0
            elif c == ord('!'):
                assert say is not None, s
                yield say
                say = None
        if 'virtio_blk_req_complete' in s:
            assert s.endswith('status 0'), s
            if say is not None:
                say += 1
    assert say is None, 'Kapanmamış ölçüm'


def komut(c, ad, yol, adres):
    ham = c.komut(f'baslat {ad} {yol} {adres}')
    kod = c.komut('sonuc')
    assert kod == b'0\n', (yol, ham, kod)
    on, son = ham.split(b'!\n')
    assert on == b'~\n' + CIKTI.get(yol, b''), (yol, on)
    tik, hz, bellek, *pay = map(int, son.splitlines())
    if yol == 'liste':
        toplam, ilk = pay
        assert 0 < ilk < toplam < tik, son
        print('Dizin tikleri', tik, toplam, ilk, f'çağrı payı %{100 * toplam / tik:.2f}')
    else:
        assert not pay, son
    assert tik > 0 and hz > 0 and 1_000_000_000 % hz == 0 and bellek > 0, (yol, son)
    return tik * (1_000_000_000 // hz), bellek


def kos(w, elf, adres, boz):
    iz = w / 'iz'
    # Boş konukta sanal saat gerçek saatle ilerler. Konak diskinin FLUSH bekleyişi komut sayısına karışmasın.
    ek = ('-icount', 'shift=0,sleep=on', '-no-reboot', '-set', 'drive.d0.cache=unsafe',
          '-trace', 'enable=virtio_blk_req_complete', '-trace', 'enable=pl011_write', '-D', str(iz))
    sonuc = {}
    with kabuk_ac(w / 'q', Path('build/kem_os.img'), dosyalar=girdi(elf),
                  ek=ek, acilista=lambda q: None) as (c, q, _):
        assert not q.call('query-kvm')['enabled'] and len(q.call('query-cpus-fast')) == 1
        for ad, yollar in TAVAN.items():
            for yol in yollar:
                assert yol not in sonuc
                sonuc[yol] = komut(c, ad, yol, adres[ad])
        if boz:
            for ad, yol in [('duzenle', 'cift'), ('daha', 'tekrar')]:
                sonuc[yol] = komut(c, ad, yol, adres[ad])
    disk = w / 'q/disk.img'
    fat = host_fat(disk, host_liste(disk)[1][1])
    fat.verify_info()
    for ad in ('t', 'son', 'kopya'):
        assert fat.get('VERI/' + ad + '.txt') == VERI, ad
    return {yol: (say, istek, bellek)
            for (yol, (say, bellek)), istek in zip(sonuc.items(), istekler(iz), strict=True)}


def ihlal(olcum, tavan):
    komutlar, istekler, bellekler = zip(*olcum)
    komut, istek, bellek = tavan
    if istek and min(istekler) == 0:
        return 'eksik iz'
    if max(istekler) > istek:
        return 'istek'
    if median(komutlar) > komut:
        return 'komut'
    if max(bellekler) > bellek:
        return 'bellek'
    return None


def denetle(turlar):
    asimlar = []
    for yollar in TAVAN.values():
        for yol, tavan in yollar.items():
            sayilar = [tur[yol] for tur in turlar]
            komut, istek, bellek = zip(*sayilar)
            print('UY192', yol, median(komut), median(istek), max(bellek), sayilar)
            hata = ihlal(sayilar, tavan)
            if hata:
                asimlar.append((yol, hata, tavan, sayilar))
    assert not asimlar, asimlar
    # Son açılışta gerçekten iki kez dizin oku ve aramayı yinele.
    for yol, tavan, neden in [('cift', TAVAN['duzenle']['liste'], 'istek'),
                              ('tekrar', TAVAN['daha']['sayfa'], 'komut')]:
        veri = turlar[-1][yol]
        assert ihlal([veri], tavan) == neden, (yol, veri, tavan)
        print('Bozma reddedildi', yol, neden, veri)
    tavan = TAVAN['duzenle']['liste']
    assert ihlal([(1, 0, 1)], tavan) == 'eksik iz'
    assert ihlal([(1, 1, tavan[2] + 1)], tavan) == 'bellek'


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    os.environ.update(KEMGU_ARM_HIZ='tcg', KEMGU_ELF_ONBELLEK='0')
    with TemporaryDirectory(dir='build', prefix='u192-') as dizin:
        w = Path(dizin)
        elf, adres = programlar(w)
        olcum = []
        for tur in range(3):
            d = w / str(tur)
            d.mkdir()
            olcum.append(kos(d, elf, adres, tur == 2))
        denetle(olcum)
