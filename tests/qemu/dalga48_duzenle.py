"""Düzenleyicinin FAT içeriği, QMP görünümü ve klavye karesi süreleri."""

import gorunum139
import os
from pathlib import Path
from statistics import median
import struct
import subprocess
from time import perf_counter

from bekle import bekle
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga33_pencere_kahin import git
from dalga41_kur_qemu import acilis_konsolu, veri_yukle
from dalga42_masaustu_kahin import dugme_bekle, uygulama_hucre
from dalga43_profil import surec_sayfalari
from duzenle_kahin import yaz
from surec_kahin import kullanici_bellek


# Dizinleme ekran okumasından hızlı bitebilir. Ölçüm kaydedildikten sonra ilk
# önizleme karesi iki saniye ekranda tutulur; sunulmadıysa ekranda yine görünmez.
ILK_SUNUM = '''                için oturum89: oturumlar {
                    güvensiz { eğer oturum89.belge.onizleme ve dalga89_tutulan==0 { dalga89_tutulan=1; sis_uyu(2000); } }
                }
'''


def profil_kaynagi(kaynak, w, *, tum_tuslar=False):
    s = kaynak.read_text(encoding='utf-8')
    bas = '                değişken sayfa: mantıksal=t.tur==MENU_DUZENLE'
    son = '                } değilse eğer değil masa_odak_ciz(&değişken h,&m,olay+64,baglam) { ver 3; }\n'
    assert s.count(bas) == 1
    i = s.index(bas)
    j = s.index(son, i) + len(son)
    assert 'belge_hucreleri_al(' in s[i:j] and 'belge_hucre_farki(' in s[i:j]
    if tum_tuslar:
        # Menü de aynı kodu okur. Ölçüm, kopyalama bayrağının bulunduğu dalda kalmalı.
        yer = '\n            değişken kopyalandi: mantıksal=yanlış;\n'
        assert s.count(yer) == 1
        kod = '\n            değişken kod: tam64=sis_alan(olay,1);\n'
        i = s.rindex(kod, 0, s.index(yer)) + 1
        assert s[i:s.index(yer)].count('\n') <= 6
        j = s.index('            eğer kopyalandi {', i)
        assert 'dosya_tus(' in s[i:j] and 'belge_tus(' in s[i:j]
    s = (s[:i] + '                değişken dalga48_bas: tam64=masa_profil_saat();\n'
         + s[i:j] + '                güvensiz {\n'
         '                    değişken adres: tam64=(&dalga48_kare_sure) olarak *tam64 olarak tam64;\n'
         '                    term_sayi_koy(adres,0,masa_profil_saat()-dalga48_bas);\n'
         '                    term_sayi_koy((&dalga93_cizim) olarak *tam64 olarak tam64,0,masa_profil_cizim);\n'
         '                    term_sayi_koy((&dalga93_sunum) olarak *tam64 olarak tam64,0,masa_profil_sunum);\n'
         '                    dalga48_kare_adet=dalga48_kare_adet+1;\n'
         '                }\n' + (ILK_SUNUM if tum_tuslar else '') + s[j:])
    p = w / 'masaustu.kem'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s + '\nküresel değişken dalga48_kare_sure: tam64=0;\n'
                 'küresel değişken dalga93_cizim: tam64=0;\n'
                 'küresel değişken dalga93_sunum: tam64=0;\n'
                 'küresel değişken dalga48_kare_adet: tam64=0;\n'
                 + ('küresel değişken dalga89_tutulan: tam64=0;\n' if tum_tuslar else ''), encoding='utf-8')
    return p


def kare_oku(c, elf, *, sure=3, asamalar=None):
    semboller = subprocess.check_output(['llvm-nm', '--defined-only', elf], text=True)
    adresler = {l.split()[-1]: int(l.split()[0], 16) for l in semboller.splitlines()
                if l.endswith((' dalga48_kare_sure', ' dalga48_kare_adet', ' dalga93_cizim', ' dalga93_sunum'))}
    assert adresler.keys() == {'dalga48_kare_sure', 'dalga48_kare_adet', 'dalga93_cizim', 'dalga93_sunum'}
    pid = c.sayi('ksv_ekran_sahibi')
    cr3, = [k for p, _, k in surec_sayfalari(c) if p == pid]

    def sayi(ad):
        return struct.unpack('<Q', kullanici_bellek(c, cr3, adresler[ad], 8))[0]

    def kare(tus):
        once = sayi('dalga48_kare_adet')
        c.vurus(tus)
        bekle('Düzenleyici karesi', lambda: sayi('dalga48_kare_adet'),
              lambda n: n > once, sure=sure, surec=c.p)
        assert sayi('dalga48_kare_adet') == once + 1
        cevrim = sayi('dalga48_kare_sure')
        assert cevrim > 0
        if asamalar is not None:
            asamalar.append((sayi('dalga93_cizim'), sayi('dalga93_sunum')))
        return cevrim

    return kare


def satir(i):
    return f'Satir {i:05} '.encode().ljust(63, b'z') + b'\n'


def metin_dizini_ac(c):
    c.vurus('f1', 'alt')
    c.vurus('ret')
    uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
    y, _ = uygulama_hucre(c, *gorunum139.dosya(), 'METIN/', on=gorunum139.DIZIN, satirlar=7)
    git(c, gorunum139.dosya()[0]+16, y + 6)
    for _ in range(2):
        dugme_bekle(c, True)
        dugme_bekle(c, False)


def satira_git(c, no):
    c.vurus('g', 'ctrl')
    yaz(c, str(no))
    c.vurus('ret')


def buyuk_kos(w, nvme, sata, veri, elf, ornek):
    from dalga43_masaustu import ACILIS, baslat, kapat

    temel = os.environ.get('DALGA48_DUZENLE_TEMEL') == '1'
    girisler = {'kucuk.txt': 1024, 'buyuk.txt': 16384}
    dosyalar = {ad: b''.join(satir(i) for i in range(1, adet+1)) for ad, adet in girisler.items()}
    dosyalar['sinir.txt'] = b'a' * 4194305
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'dosyalar\nterminal\nkapat\n'},
                        '': {'masaustu.elf': elf.read_bytes()}, 'metin': dosyalar})

    def metin(c, no):
        return uygulama_hucre(c, *gorunum139.belge(3, 1), f'atir {no:05}', satirlar=(gorunum139.durum(3)[1]-gorunum139.belge(3)[1])//16)

    def ac(c, ad, adet=None):
        y, _ = uygulama_hucre(c, *gorunum139.dosya(), ad, satirlar=7)
        git(c, gorunum139.dosya()[0]+16, y + 6)
        dugme_bekle(c, True)
        dugme_bekle(c, False)
        bas = perf_counter()
        dugme_bekle(c, True)
        dugme_bekle(c, False)
        git(c, 1180, 640)
        if adet is None:
            ileti = 'Belge açılamadı' if temel else 'Belge çok büyük'
            if temel:
                uygulama_hucre(c, *gorunum139.durum(3), ileti, arka=gorunum139.ALT)
            else:
                uygulama_hucre(c, *gorunum139.kutu(1280, 800, 3), ileti,
                               on=gorunum139.HATA_ON, arka=gorunum139.HATA)
                c.vurus('esc')
        else:
            metin(c, 1)
            acilis = 1000 * (perf_counter() - bas)
            kare = kare_oku(c, elf)
            bas = perf_counter()
            kare('pgdn')
            metin(c, 9)
            kaydir = 1000 * (perf_counter() - bas)
            satira_git(c, adet * 3 // 4)
            metin(c, adet * 3 // 4)
            sureler = [kare(tus) for tus in ('pgup', 'pgdn') * 7]
            bas = perf_counter()
            satira_git(c, adet)
            _, ekran = metin(c, adet)
            son = 1000 * (perf_counter() - bas)
            print(f'DALGA48 DÜZENLE {ad} aç {acilis:.1f} ms, sayfa kaydır {kaydir:.1f} ms, sona git {son:.1f} ms, '
                  f'kare medyan {median(sureler):.0f} TSC, örnekler {sureler}', flush=True)
            if ad == 'buyuk.txt':
                ornek.write_bytes(ekran.read_bytes())
                c.vurus('x')
                bas = perf_counter()
                c.vurus('s', 'ctrl')
                uygulama_hucre(c, *gorunum139.durum(3), 'Kaydedildi', arka=gorunum139.ALT)
                print(f'DALGA48 DÜZENLE {ad} kaydet {1000 * (perf_counter() - bas):.1f} ms', flush=True)
        c.vurus('f4', 'alt')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        metin_dizini_ac(c)
        ac(c, 'kucuk.txt', girisler['kucuk.txt'])
        if temel:
            ac(c, 'buyuk.txt')
        else:
            ac(c, 'buyuk.txt', girisler['buyuk.txt'])
            ac(c, 'sinir.txt')
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()

    if temel:
        assert Fat(veri.read()).get('/METIN/buyuk.txt') == dosyalar['buyuk.txt']
    else:
        fat = Fat(veri.read())
        once = dosyalar['buyuk.txt']
        assert fat.get('/METIN/buyuk.txt') == once[:-64] + b'x' + once[-64:]
        assert fat.get('/METIN/sinir.txt') == dosyalar['sinir.txt']
        fat.verify_info()


def renk_kos(w, nvme, sata, veri, elf, ornek):
    from dalga43_masaustu import ACILIS, baslat, kapat

    metin = 'işlev main() -> tam32 {\n    değişken n: tam32=7;\n    ver n;\n}\n/*\nsürer\neğer yorum\n*/\n'.encode()
    veri_yukle(w, veri, {'ayarlar': {'sistem.cfg': b'ekran=1280x800\n',
                                    'menu': b'dosyalar\nterminal\nkapat\n'},
                        '': {'masaustu.elf': elf.read_bytes()},
                        'metin': {'ornek.kem': metin, 'ornek.txt': metin}})

    def ac(c, ad):
        y, _ = uygulama_hucre(c, *gorunum139.dosya(), ad, satirlar=7)
        git(c, gorunum139.dosya()[0]+16, y + 6)
        for _ in range(2):
            dugme_bekle(c, True)
            dugme_bekle(c, False)
        git(c, 1180, 640)

    with boot(w, nvme, nvme, sata, **ACILIS) as (q, p, ser):
        c = acilis_konsolu(w, q, p, ser)
        konum = baslat(c)
        metin_dizini_ac(c)
        ac(c, 'ornek.kem')
        satira_git(c, 2)
        _, ekran = uygulama_hucre(c, *gorunum139.belge(), 'işlev', on=65495)
        ornek.write_bytes(ekran.read_bytes())
        uygulama_hucre(c, *gorunum139.belge(3, len('    değişken n: tam32='), 1), '7', on=16760156)
        satira_git(c, 7)
        uygulama_hucre(c, *gorunum139.belge(3, 1), 'ğer yorum', on=8563860, satirlar=7)
        satira_git(c, 5)
        c.vurus('delete')
        satira_git(c, 7)
        uygulama_hucre(c, *gorunum139.belge(3, 1), 'ğer', on=65495, satirlar=7)
        c.vurus('z', 'ctrl')
        satira_git(c, 7)
        uygulama_hucre(c, *gorunum139.belge(3, 1), 'ğer yorum', on=8563860, satirlar=7)
        c.vurus('f4', 'alt')
        uygulama_hucre(c, *gorunum139.baslik(2), 'Dosyalar', arka=gorunum139.ODAK)
        ac(c, 'ornek.txt')
        satira_git(c, 2)
        uygulama_hucre(c, *gorunum139.belge(), 'işlev')
        c.vurus('esc', 'ctrl', 'shift')
        kapat(c, konum, esc=False)
        c.shutdown()
    fat = Fat(veri.read())
    assert fat.get('/METIN/ornek.kem') == fat.get('/METIN/ornek.txt') == metin
    print('DALGA48 RENK anahtar sözcük, sayı, çok satırlı yorum ve düz metin', flush=True)
