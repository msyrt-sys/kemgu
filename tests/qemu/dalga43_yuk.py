"""Tohumlu masaüstü iş yükü, yerel ağ eşleri ve QMP bellek örnekleri."""

import gorunum139
import argparse
import csv
from contextlib import ExitStack
from pathlib import Path
from random import Random
from statistics import linear_regression
import struct
from time import monotonic, sleep

from ag_arac_kahin import komut
from bekle import bekle
from dalga12_kahin import boot
from dalga33_pencere_kahin import git, uygulamayi_kapat
from dalga36_terminal_kahin import satiri_bul
from dalga37_kimlik_qemu import SshConsole
from dalga37_openssh_qemu import indirme_sunuculari, sshd
from dalga39_https_qemu import DUZ, IP
from dalga42_masaustu_kahin import dugme_bekle, tus_vur, uygulama_hucre
from dalga42_saglam_kahin import masa_bellek, semboller
from dalga43_profil import surec_sayfalari
from surec_elf import derle
from surec_imaj import imajlar


ANA = gorunum139.hucre()
SATIR = (gorunum139.durum(1)[1]-ANA[1])//16
KOMUT = 'baslat masaustu oturum'
# Ham ELF verisi yüklemeden sonra yaşamaz. Plan ve süreç adları için pay kalır.
YUKLEME_HEAP_PAYI = 512 * 1024


def tikla(c, x, y):
    git(c, x, y)
    dugme_bekle(c, True)
    dugme_bekle(c, False)


def menuden(c, indis, ad):
    # 776 piksel çalışma alanında sekiz satırlık varsayılan menü.
    tikla(c, 40, 787)
    tikla(c, 40, 776 - 8 - 6 - 26*(8-indis) + 13)
    uygulama_hucre(c, *gorunum139.baslik(2), ad, arka=gorunum139.ODAK)


def kapat(c, *, kirli=False):
    tikla(c, *gorunum139.kapat(2))
    if kirli:
        # Geri silmek değişiklik geçmişini sıfırlamaz.
        uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Kaydetmeden kapat? E/H', arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
        tus_vur(c, 'e')
    uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)


def komut_yuku(c, sayac):
    metin = f'terminal {sayac}'
    c.input(f'echo {metin}')
    _, y = satiri_bul(c, metin, baslangic=ANA, satirlar=SATIR)
    satiri_bul(c, '> ', sonra=y, baslangic=ANA, satirlar=SATIR)


def pencere_yuku(c, _sayac):
    menuden(c, 0, 'Terminal 2')
    tus_vur(c, 'tab', 'alt')
    uygulama_hucre(c, *gorunum139.baslik(1), 'Terminal 1', arka=gorunum139.ODAK)
    tus_vur(c, 'tab', 'alt')
    uygulama_hucre(c, *gorunum139.baslik(2), 'Terminal 2', arka=gorunum139.ODAK)
    kapat(c)


def kopyalama_yuku(c, _sayac):
    menuden(c, 1, 'Dosyalar')
    y, _ = uygulama_hucre(c, *gorunum139.dosya(), 'alpha.txt', satirlar=5)
    tikla(c, gorunum139.dosya()[0]+12, y + 8)
    tus_vur(c, 'f5')
    uygulama_hucre(c, *gorunum139.istem(), 'Kopyala hedefi: ', arka=gorunum139.ALT)
    c.input('kopya.txt')
    y, _ = uygulama_hucre(c, *gorunum139.dosya(satir=2), 'kopya.txt', satirlar=4)
    tikla(c, gorunum139.dosya()[0]+12, y + 8)
    tus_vur(c, 'delete')
    uygulama_hucre(c, *gorunum139.kutu(1280, 800), 'Silinsin mi? E/H', arka=gorunum139.BOLME, on=gorunum139.BEYAZ)
    tus_vur(c, 'e')
    git(c, 600, 400)
    uygulama_hucre(c, gorunum139.dosya()[0], y, '         ')
    kapat(c)


def duzenleyici_yuku(c, _sayac):
    menuden(c, 2, 'Düzenle')
    tus_vur(c, 'a')
    uygulama_hucre(c, *gorunum139.belge(2), 'a')
    tus_vur(c, 'backspace')
    uygulama_hucre(c, *gorunum139.belge(2), ' ', arka=gorunum139.ODAK)
    kapat(c, kirli=True)


def ssh_yuku(c, sayac, kullanici, port):
    for ad in ('pty', 'tuslar', 'winch'):
        (c.w / ad).unlink(missing_ok=True)
    c.input(f'ssh -i /diskler/usb0p2/veri/client {kullanici}@{IP}:{port}')
    pty = c.w / 'pty'
    bekle('Yerel SSH oturumu', lambda: pty.exists() and pty.stat().st_size,
          sure=35, surec=c.p)
    satiri_bul(c, 'Ağaç İş', renk=bytes.fromhex('aa0000'), baslangic=ANA, satirlar=SATIR)
    metin = f'yerel {sayac}'
    c.input(metin)
    tuslar = c.w / 'tuslar'
    bekle('Yerel SSH girdi kaydı', lambda: tuslar.is_file() and tuslar.read_bytes(),
          lambda veri: veri == metin.encode() + b'\r', sure=10, surec=c.p)
    c.vurus('q')
    satiri_bul(c, '> ', baslangic=ANA, satirlar=SATIR)


def indirme_yuku(c, _sayac, web):
    adet = len(web.satirlar)
    c.input('indir https://dalga39.test/duz /ram/download.txt')
    bekle('Yerel HTTPS isteği', lambda: [s[0] for s in web.satirlar[adet:]],
          lambda yollar: yollar == ['/duz'], sure=30, surec=c.p)
    _, y = satiri_bul(c, f'indir tamam {len(DUZ)}', baslangic=ANA, satirlar=SATIR)
    satiri_bul(c, '> ', sonra=y, baslangic=ANA, satirlar=SATIR)


def kabuk_bolge_olc(c):
    bas = c.symbols['__heap_start']
    son = c.sayi('kem_bump')
    bolge = c.sayi('kabuk_tur_bolge')
    assert bolge != c.sayi('kem_global_bolge'), 'Kabuk bölgesi yerine genel bölge ölçüldü'
    assert bas <= bolge <= son - 16, ('Kabuk bölge adresi', hex(bolge), hex(bas), hex(son))
    blok, adet = struct.unpack('<QI', c.mem(bolge, 12))
    assert 0 < adet <= (son - bas) // 65536, ('Kabuk bölge blok sayısı', adet)
    kullanilan = 0
    gorulen = set()
    for _ in range(adet):
        assert bas <= blok <= son - 24 and blok not in gorulen, ('Kabuk bölge zinciri', hex(blok))
        gorulen.add(blok)
        sonraki, kapasite, bayt = struct.unpack('<3Q', c.mem(blok, 24))
        assert bayt <= kapasite <= son - blok - 24, ('Kabuk bölge blok boyu', hex(blok), kapasite, bayt)
        kullanilan += bayt
        blok = sonraki
    assert blok == 0, ('Kabuk bölge başlığı ve zincir uzunluğu farklı', adet, hex(blok))
    return adet, kullanilan


def ornekle(c, adresler, kabuk_bolge):
    ek_ornek = (lambda: kabuk_bolge_olc(c)) if kabuk_bolge else None
    olcum = masa_bellek(c, adresler, ek_ornek=ek_ornek)
    surecler = len(list(surec_sayfalari(c)))
    assert surecler == 1, ('Masaüstü boşta süreç sayısı', surecler)
    return (*olcum, surecler)


def yuk(c, elf, oturum, web, sure, aralik, durak, tohum, olcum, ekran, masa_sinir=None, olay_sinir=None,
        kabuk_bolge=False, en_az_yuk=0, blok_sinir=None, cekirdek_sinir=None):
    port, kullanici, anahtar, _, log = oturum
    for satir in ('disa HOME=/ram', 'mkdir /ram/.ssh',
                  f'yaz /ram/.ssh/known_hosts [{IP}]:{port} ssh-ed25519 {anahtar}',
                  'yaz /ram/alpha.txt icerik', 'ag dns tcp 10.0.2.100', 'cd /ram'):
        komut(c, satir)
    c.expected = c.output()
    konum = len(c.expected)
    c.input(KOMUT)
    _, ilk = uygulama_hucre(c, *gorunum139.hucre(), '> ')
    ekran.write_bytes(ilk.read_bytes())
    adresler = semboller(elf)
    assert len(adresler) == 5, adresler
    olaylar = {
        'terminal': komut_yuku,
        'pencere': pencere_yuku,
        'kopyala': kopyalama_yuku,
        'duzenle': duzenleyici_yuku,
        'ssh': lambda c, n: ssh_yuku(c, n, kullanici, port),
        'indir': lambda c, n: indirme_yuku(c, n, web),
    }
    sayaclar = dict.fromkeys(olaylar, 0)
    r = Random(tohum)
    bas = monotonic()
    zamanlar = []
    with olcum.open('w', encoding='utf-8', newline='') as dosya:
        yaz = csv.writer(dosya)
        alanlar = ('kabuk_blok', 'kabuk_bayt') if kabuk_bolge else ()
        yaz.writerow(('saniye', *olaylar, 'kem_heap_kullanimi', 'bos_cerceve', 'masa_ayrilan',
                      'masa_canli', 'masa_bolge', 'cekirdek_bolge', 'cekirdek_canli', *alanlar, 'surec'))

        def ornek_kaydet(simdi):
            kayit = ornekle(c, adresler, kabuk_bolge)
            gecen = round(simdi - bas, 3)
            yaz.writerow((gecen, *sayaclar.values(), *kayit))
            dosya.flush()
            zamanlar.append((gecen, kayit, sum(sayaclar.values())))
            print(f'DALGA43 BELLEK {gecen}s {sayaclar} {kayit}', flush=True)
            ilk = zamanlar[0][1]
            assert kayit[1] == ilk[1], ('Boş fiziksel çerçeve sayısı değişti', ilk[1], kayit[1])
            yuklenen = sayaclar['ssh'] + sayaclar['indir']
            assert kayit[6] - ilk[6] <= (1 + yuklenen) * YUKLEME_HEAP_PAYI, (
                'Yükleme sonrasında çekirdeğin canlı yığını büyüdü', yuklenen, ilk[6], kayit[6]
            )

        ornek_kaydet(bas)
        sonraki_ornek = bas + aralik
        sonraki_olay = bas
        son = bas + sure
        sira = []
        while True:
            simdi = monotonic()
            yuklenen = sayaclar['ssh'] + sayaclar['indir']
            if simdi >= son and yuklenen >= en_az_yuk and all(sayaclar.values()):
                ornek_kaydet(simdi)
                break
            if simdi >= sonraki_ornek:
                ornek_kaydet(simdi)
                sonraki_ornek = bas + (int((simdi - bas) // aralik) + 1) * aralik
            if simdi < sonraki_olay:
                sinir = min(sonraki_ornek, sonraki_olay)
                if yuklenen >= en_az_yuk and all(sayaclar.values()):
                    sinir = min(sinir, son)
                sleep(max(0, sinir - monotonic()))
                continue
            if not sira:
                sira = list(olaylar)
                r.shuffle(sira)
                sira.reverse()
            ad = sira.pop()
            print(f'DALGA43 YÜK {ad} {sayaclar[ad] + 1}', flush=True)
            olaylar[ad](c, sayaclar[ad] + 1)
            sayaclar[ad] += 1
            bekle('İş yükünden sonra yalnız masaüstü kaldı',
                  lambda: len(list(surec_sayfalari(c))), lambda n: n == 1,
                  sure=15, surec=c.p)
            if kabuk_bolge:
                ornek_kaydet(monotonic())
            sonraki_olay = monotonic() + durak

    if blok_sinir is not None:
        ilk = zamanlar[0][1][7]
        buyume = max(o[7] for _, o, _ in zamanlar) - ilk
        assert buyume <= blok_sinir, ('Kabuk bölgesi blok büyümesi', ilk, buyume, blok_sinir)
    assert b'PANIK' not in c.output()[konum:], c.output()[konum:]
    assert f'Accepted publickey for {kullanici} from 127.0.0.1' in log.read_text(encoding='utf-8')
    uygulamayi_kapat(c, konum, KOMUT)
    assert DUZ in komut(c, 'cat /ram/download.txt')
    c.expected = c.output()
    isinmis = [(s, o, n) for s, o, n in zamanlar if s >= aralik * 2]
    if kabuk_bolge:
        # Olay ile alınan sık örnekler eğimi örnekleme yoğunluğuna göre ağırlıklandırmasın.
        zaman_kutulari = {int(ornek[0] // aralik): ornek for ornek in isinmis}
        isinmis = list(zaman_kutulari.values())
    if len(isinmis) >= 3:
        x, _, olay_adedi = zip(*isinmis)
        for i, ad in ((0, 'kem_heap_kullanimi'), (3, 'masa_canli'), (4, 'masa_bolge'), (6, 'cekirdek_canli')):
            y = [o[i] for _, o, _ in isinmis]
            egim = linear_regression(x, y).slope * 3600
            print(f'DALGA43 EĞİM {ad} {egim:.1f} bayt/saat, {len(x)} örnek', flush=True)
            if ad == 'cekirdek_canli' and cekirdek_sinir is not None:
                assert len(x) >= 3 and egim <= cekirdek_sinir, ('Çekirdek canlı yığın eğimi', egim, cekirdek_sinir)
            if ad == 'masa_bolge':
                if masa_sinir is not None:
                    assert egim <= masa_sinir, ('Kalıcı masaüstü bölgesi eğimi (bayt/saat)', egim, masa_sinir)
                if olay_sinir is not None:
                    assert olay_adedi[-1] > olay_adedi[0], 'Isınma sonrasında iş yükü kalmadı'
                    olay_egimi = linear_regression(olay_adedi, y).slope
                    print(f'DALGA45 EĞİM {ad} {olay_egimi:.1f} bayt/olay', flush=True)
                    assert olay_egimi <= olay_sinir, ('Kalıcı masaüstü bölgesi eğimi (bayt/olay)', olay_egimi, olay_sinir)
    elif any(sinir is not None for sinir in (masa_sinir, olay_sinir, cekirdek_sinir)):
        raise AssertionError('Bellek eğimi için ısınmadan sonra en az üç örnek gerekli')
    print(f'DALGA43 YÜK OK {zamanlar[-1][0]} saniye, {len(zamanlar)} örnek {sayaclar}', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('calisma', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--kaynak', type=Path, default=Path('test/kullanici/masaustu.kem'))
    p.add_argument('--sure', type=int, default=4 * 3600)
    p.add_argument('--aralik', type=int, default=300)
    p.add_argument('--durak', type=float, default=30)
    p.add_argument('--tohum', type=int, default=43)
    p.add_argument('--olcum', type=Path, required=True)
    p.add_argument('--ornek', type=Path, required=True)
    p.add_argument('--masa-sinir', type=float)
    p.add_argument('--olay-sinir', type=float)
    p.add_argument('--kabuk-bolge', action='store_true')
    p.add_argument('--en-az-yuk', type=int, default=0)
    p.add_argument('--blok-sinir', type=int)
    p.add_argument('--cekirdek-sinir', type=float)
    a = p.parse_args()
    if a.blok_sinir is not None and not a.kabuk_bolge:
        p.error('--blok-sinir için --kabuk-bolge gerekli')
    if a.en_az_yuk < 0 or (a.blok_sinir is not None and a.blok_sinir < 0):
        p.error('Yük adedi ve blok sınırı negatif olamaz')
    if min(a.sure, a.aralik) < 1:
        p.error('Süre ve ölçüm aralığı pozitif olmalı')
    if not 0 < a.durak <= 300:
        p.error('Olaylar arası durak 0–300 saniye arasında olmalı')
    w = a.calisma.resolve()
    elf = w / 'masaustu.elf'
    programlar = {}
    for ad, kaynak in (('masaustu', a.kaynak), ('ssh', Path('test/kullanici/ssh.kem')),
                       ('indir', Path('test/kullanici/indir.kem'))):
        hedef = w / f'{ad}.elf'
        derle(a.derleyici, kaynak, hedef)
        programlar[hedef.name] = hedef.read_bytes()
    with ExitStack() as yigin:
        oturum = yigin.enter_context(sshd(w))
        port, _, _, client, _ = oturum
        web, kok, fwd = indirme_sunuculari(w, yigin)
        usb, nvme, sata = imajlar(w, programlar, dosyalar={'client': client}, guven_pem=kok)
        ssh_yon = f',guestfwd=tcp:{IP}:{port}-cmd:nc -N 127.0.0.1 {port}'
        ag = ('-netdev', f'user,id=n0,restrict=on{fwd}{ssh_yon}', '-device', 'e1000,id=nic0,netdev=n0')
        with boot(w, usb[0], nvme, sata, klavye='ps2', gop_coz=(1280, 800),
                  ag_aygitlari=ag, cpu_modeli='max,+rdrand') as (q, proc, seri):
            c = SshConsole(w, q, proc, seri)
            bekle('Yerel ağ adresi', lambda: int.from_bytes(c.mem(c.sayi('ag_l5'), 4), 'little'),
                  lambda durum: durum == 3, sure=25, surec=proc)
            yuk(c, elf, oturum, web, a.sure, a.aralik, a.durak, a.tohum, a.olcum, a.ornek, a.masa_sinir, a.olay_sinir,
                a.kabuk_bolge, a.en_az_yuk, a.blok_sinir, a.cekirdek_sinir)
            c.shutdown()


if __name__ == '__main__':
    main()
