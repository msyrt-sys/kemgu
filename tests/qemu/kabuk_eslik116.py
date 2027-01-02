"""G200, G242 ve iki seri kabuğun ortak komut sözleşmesi."""
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import sys

from ag104 import CEKIRDEK, SeriAkis, SurecConsole, boot, cekirdek_derle, derle, imajlar, kabuk_ac, seri_komut
from arm_kabuk_parite import ISTEM
from bekle import bekle
from dalga12_kahin import RTC
from hizmet111 import baglan
from http111 import VERI, iste, yanit
from kabuk102 import KAYNAK, OTURUM
from kapanis111 import x86_yaz
from smp_kahin import arm_soket_bos, bellek, sayac, semboller
from surec108 import zincir_elf

IMAJ = Path('build/kem_os.img').resolve()
VERILER = {
    'tan.ks': KAYNAK, 'A.BIN': VERI,
    'DNS.TXT': b'kemgu.test A 192.0.2.7\nkemgu.test AAAA 2001:db8::7\n',
    'BOZUK.TXT': b'kemgu.test A 192.0.2.999\n',
    'alt.ks': b'echo $#:$1:$2\n',
    'dongu.ks': 'için x içinde bir iki { echo $x }\neğer koşul -f son\necho dosya\nson\n'.encode(),
    'eksik.ks': 'echo calismamali\neğer cd /\n'.encode(),
    'dur.ks': b'echo bas\ncd /bulunmaz\necho son\n',
    'sozcuk.ks': 'echo "1 << 2"\niçin f içinde "a b" c { echo $f }\necho \'$1\' "$1"\n'.encode(),
}
HAZIR = b'KABUK_HAZIR\n'


def paket(w, d, arm):
    dosya = {'surec108.elf': zincir_elf(w, d, arm=arm)}
    for ad in ('sunucu', 'echo', 'wc', 'hesap', 'kedi', 'grep'):
        elf = w/f'{ad}.elf'
        derle(d, Path(f'test/kullanici/{ad}.kem'), elf, arm=arm)
        dosya[elf.name] = elf.read_bytes()
    return dosya


def arm_tcp_iade(q, w, sim):
    # HTTP istemcisi kapandı. Tek kabul edilmiş akış FIN ve TIME_WAIT
    # boyunca kalabilir, süreç FD'si ile dinleyici hemen bırakılmış olmalı.
    sk = sayac(q, w, sim['sk_alan'])
    assert sk

    def kalan():
        tablo = bellek(q, w, sk, 32*1024)
        kayitlar = [i for i in range(0, len(tablo), 1024) if any(tablo[i:i+8])]
        assert len(kayitlar) <= 1, kayitlar
        for i in kayitlar:
            # SkKayit.tur, durum ve ARM AV_FD.
            assert int.from_bytes(tablo[i+8:i+12], 'little') == 1
            assert int.from_bytes(tablo[i+12:i+16], 'little') == 2
            assert not any(tablo[i+768:i+776])
        return kayitlar

    bekle('ARM HTTP son ACK ve TCP iadesi', kalan, lambda v: not v, sure=15, aralik=.1)


def bos(q, w, sim, c, ilk):
    # Süreç havuzları FD tablolarını da taşır. Çerçeve ve soketleri ayrıca say.
    def oku(ad):
        return sayac(q, w, sim[ad])

    if c is None:
        arm_soket_bos(q, w, sim)
    q.call('stop')
    try:
        if c is None:
            assert oku('ael_bos') == 3584 and not any(bellek(q, w, oku('ael_sahip'), 3584*8))
            assert not oku('ael_dolu') and not any(bellek(q, w, oku('ael_isler'), 64))
            adim = 1024
        else:
            assert not oku('kxs_havuz_dolu') and not oku('kxs_yetim')
            # KXS_KAYIT_BOYU, KXS_DURUM_OFS ve bitişik PID alanı.
            kayitlar = bellek(q, w, sim['kdl_dilim_tablo'], 8*272)
            assert all(kayitlar[i+160:i+176] == bytes(16) for i in range(0, len(kayitlar), 272))
            son = c.bos_cerceve()
            assert son == ilk, (ilk, son)
            adim = 53248
        sk = oku('sk_alan')
        assert sk
        tablo = bellek(q, w, sk, 32*adim)
        assert all(tablo[i:i+8] == bytes(8) for i in range(0, len(tablo), adim))
    finally:
        q.call('cont')


def dene(w, n, s, q, c=None):
    arm = c is None
    mimari = 'ARM64' if arm else 'x86_64'
    sim = semboller(IMAJ.with_suffix('.elf') if arm else w/'k.elf')
    assert len(q.call('query-cpus-fast')) == n
    assert (max(1, sayac(q, w, sim['kas_adet'])) if arm else sayac(q, w, sim['smp_cevrimici'], 4)) == n

    def komut(satir):
        if arm:
            return s.komut(satir, sure=40)
        b = seri_komut(s, satir)
        assert b.startswith(b'\n') and b.endswith(HAZIR), (satir, b)
        b = b[1:-len(HAZIR)]
        if satir.startswith('oldur -DURDUR ') and not b:
            return s.bekle(f'[{satir.split()[-1]}] durdu\n'.encode(), 10)
        return b

    assert komut('ag ayarla 10.0.2.15/24 10.0.2.2') == b'AG AYAR OK\n'
    ilk = None if arm else c.bos_cerceve()
    sonuc = liste(komut) if n == 4 else []
    for k, hedef in IKAME if n == 4 and not arm else ():
        assert komut(k) == (hedef+'\n').encode(), (k, komut(k))
    if not arm and n == 4:
        # ag_dns_s_kur, ilk başarılı yüklemede bir kez beş çerçeve ayırır.
        # İkinci açılışta yeni çerçeve alınmamalı. Süreçlere kayıp payı verme.
        assert c.sayi('ag_dns_s_alan') and c.bos_cerceve() == ilk-5
        ilk -= 5
    for _ in range(2):
        b = komut('baslat surec108 zincir 3')
        print('G200', mimari, n, b, flush=True)
        # x86'da normal çıkışta ayrıca ELF adı, PID ve kod yazılır.
        ek = rb'' if arm else rb'\[surec108\.elf pid=[1-9][0-9]* cikis=0\]\n'
        assert re.fullmatch(rb'OMUR zincir 3 0\n'+ek, b), b
        assert komut('sonuc') == b'0\n'
        assert komut('ps') == b''
        bos(q, w, sim, c, ilk)
    for _ in range(2):
        satir = b'baslat sunucu http /ev/VERI'
        if arm:
            s.yaz(satir+b'\n')
        else:
            x86_yaz(s, satir)
            s.gonder(b'\r')
        s.bekle(b'HTTP dinliyor 8080\n', sure=25)
        with baglan(q, 8080) as bag:
            iste(bag)
            yanit(bag, False)
            s.bekle(b'/A.BIN\n')
            (s.yaz if arm else s.gonder)(b'\x03')
            istem = ISTEM if arm else HAZIR
            b = s.bekle(istem)
            kod = komut('sonuc')
            print('G242', mimari, n, b, kod, flush=True)
            assert b == b'^C\n'+istem and kod == b'143\n'
        assert komut('ps') == b''
        if arm:
            arm_tcp_iade(q, w, sim)
        bos(q, w, sim, c, ilk)
    return sonuc


def kos(w, programlar, arm, n):
    aygit = 'virtio-net-device' if arm else 'e1000'
    ag = ('-netdev', 'user,id=n0,restrict=on,hostfwd=tcp:127.0.0.1:0-:8080', '-device', aygit+',netdev=n0')
    if arm:
        ek = ('-smp', str(n), '-no-reboot', '-rtc', f'base={RTC.isoformat()},clock=vm')
        with kabuk_ac(w/f'vm{n}', IMAJ, dosyalar={'bin': programlar, 'veri': VERILER}, ag=ag, ek=ek) as (s, q, _):
            return dene(w, n, s, q)
    usb, nvme, sata = imajlar(w, programlar, dosyalar=VERILER)
    with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True, ag_aygitlari=ag, smp=n) as (q, p, ser):
        c = SurecConsole(w, q, p, ser)
        with ser.open('rb') as f:
            f.seek(0, 2)
            sonuc = dene(w, n, SeriAkis(p, f), q, c)
        c.expected = c.output()
        c.shutdown()
        return sonuc


KOMUTLAR = OTURUM + [
    ('ag dns', 'DNS ONBELLEK BOS'), ('ag dns temizle', 'DNS ONBELLEK BOS'),
    ('ag dns sunucu /ev/veri/DNS.TXT', 'DNS SUNUCU KAYIT 2'),
    ('ag dns sunucu /ev/veri/BOZUK.TXT', 'HATA DNS kayit dosyasi gecersiz'),
    ('ag dns sunucu kapat', 'DNS SUNUCU KAPALI'),
    ('ag dns sunucu /ev/veri/DNS.TXT', 'DNS SUNUCU KAYIT 2'),
    ('ag dns sunucu kapat', 'DNS SUNUCU KAPALI'),
    ('ag dns tcp 224.0.0.1', 'HATA ag dns tcp <IPv4|kapat>'),
    ('ag dns tcp 10.0.2.100', 'DNS TCP 10.0.2.100'), ('ag dns tcp kapat', 'DNS TCP KAPALI'),
    ('calistir -e veri/alt.ks bir iki', '2:bir:iki'), ('calistir veri/alt.ks', '0::'),
    ('calistir veri/dongu.ks', 'bir\niki\ndosya'), ('calistir -e veri/eksik.ks', 'HATA betik satir 2: betik son eksik'),
    ('calistir -e veri/dur.ks', 'bas\nHATA betik satir 2: bulunamadi'), ('echo $?', '1'),
    ('calistir veri/dur.ks', 'bas\nHATA betik satir 2: bulunamadi\nson'), ('echo $?', '0'),
    ('ayarla SAY=uc', ''), ('echo $SAY', 'uc'), ('echo "$SAY iki"', 'uc iki'),
    ('mkdir dizin', ''), ('yaz dizin/b.txt son', ''), ('yaz dizin/a.txt ilk', ''),
    ('echo dizin/*.txt', 'dizin/a.txt dizin/b.txt'), ('cat dizin/*.txt', 'ilk\nson'),
    ('echo dizin/yok*.txt', 'dizin/yok*.txt'), ('echo dizin/*.txt | wc -w', '2'),
    ('cat < son | cat', 'ilk\nson'), ('cat son | wc -l', '2'),
    ('cat son | wc -c', '8'), ('echo a b | wc -w | wc -l', '1'),
    ('echo ilk > kopya', ''), ('echo son >> kopya', ''), ('cat kopya', 'ilk\nson'),
    ('cp -r dizin yedek', ''), ('cat yedek/b.txt', 'son'), ('rm -r yedek', ''),
    ('cat yedek/b.txt', 'HATA bulunamadi'), ('sonuc', '1'),
    ('rm -r /', 'HATA kok silinemez'), ('echo x | olmayan | cat', 'HATA boru komutu bilinmiyor'),
    ('echo bir && echo iki', 'bir\niki'), ('echo bir || echo iki', 'bir'),
    ('echo bir ; echo iki', 'bir\niki'), ('echo ">"', '>'), ('echo "||"', '||'),
    ('echo "a ; b"', 'a ; b'), ('echo "a && b"', 'a && b'),
    ('echo "a 2> b"', 'a 2> b'), ('echo "a < b"', 'a < b'),
    ('wc -l < son', '2'), ('wc -c < son', '8'), ('echo son | wc -c', '4'),
    ('cd /eksik || echo toparla', 'toparla'), ('echo sol && echo sag', 'sol\nsag'),
    ('echo ilk &&', 'HATA eksik zincir komutu'), ('echo son ;', 'son'),
    # Ortak sözcük kuralı: tırnak, kaçış, genişletme, joker ve yollar.
    (r'echo "a\" ; sil son"', 'a" ; sil son'), (r'echo a\;b ; echo iki', 'a;b\niki'),
    (r'''echo '$SAY' \$SAY "$SAY"''', '$SAY $SAY uc'), ('echo a   b "c   d"', 'a b c   d'),
    ('ayarla AD="bir  iki"', ''), ('echo $AD', 'bir iki'), ('echo "$AD"', 'bir  iki'), ('echo "$AD" | cat', 'bir  iki'),
    ('mkdir "yeni klasor"', ''), ('yaz "yeni klasor/a b.txt" icerik', ''), ('cat "yeni klasor/a b.txt"', 'icerik'),
    (r"cp 'yeni klasor/a b.txt' yeni\ klasor/c.txt", ''), ('mv "yeni klasor/c.txt" "yeni klasor/d e.txt"', ''),
    ('echo "yeni klasor"/*.txt', 'yeni klasor/a b.txt yeni klasor/d e.txt'), ('cat < "yeni klasor/d e.txt" | wc -c', '6'),
    ('echo a > "bos luk"', ''), ('cat "bos luk"', 'a'), ('cat ""', 'HATA bulunamadi'),
    ('echo "dizin/*.txt"', 'dizin/*.txt'), ("echo 'dizin/*.txt' | cat", 'dizin/*.txt'), ('echo dizin/"a".*', 'dizin/a.txt'),
    ('yaz desen.txt x*y', ''), ('yaz xabc bos', ''), ('grep "x*" desen.txt | cat', 'x*y'),
    ('kosul "a b" = "a b" && echo esit', 'esit'), ('kosul "$YOK" = "" && echo bos', 'bos'),
    ('''takma sel='echo "merhaba $1"' ''', ''), ('sel "iki  kelime"', 'merhaba iki  kelime'),
    ('echo "a & b" "c &"', 'a & b c &'), ('durum "{" { "{") echo ac; *) echo yok; }', 'ac'),
    ('echo "kapanmadi', 'HATA tirnak kapanisi eksik'),
    ('calistir veri/sozcuk.ks "bir iki"', '1 << 2\na b\nc\n$1 bir iki'),
    ('cd yeni', ''), ('pwd', '/ev/yeni'), ('cat iki', 'ilk\nson'),
    ('cd ..', ''), ('pwd', '/ev'), ('ps', ''), ('isler', ''),
]


# ARM64 kabuğunda komut ikamesi yoktur.
IKAME = [
    ('echo $(echo ")") ; echo son', ')\nson'), ('echo $(echo "(")', '('), ("echo '$(pwd)'", '$(pwd)'), (r'echo \$(pwd', '$(pwd'),
    ('echo "$(echo "a  b")"', 'a  b'), ('echo $(echo "a  b")', 'a b'), ('echo "$(echo "a;b")"', 'a;b'), ('echo "$((2+3))"', '5'),
    ("echo $(echo '$SAY')", '$SAY'), ('kosul "$(echo a b)" = "a b" && echo esit', 'esit'),
]


def liste(komut):
    assert len(set(k for k, _ in KOMUTLAR)) >= 120
    sonuc = []
    for k, hedef in KOMUTLAR:
        b = komut(k)
        if k == 'ps' and hedef:
            # Durdurulan uygulamanın işlemci dilimi sayısı zamanlamaya bağlı.
            assert re.fullmatch(rb'1 durdu hesap\.elf [0-9]+\n', b), b
            b = b.rsplit(b' ', 1)[0]+b' N\n'
        if k in ('isler', 'ps', 'onplan %1', 'bekle %2', 'onplan %3'):
            hedef = hedef.replace('hesap', 'hesap.elf')
        beklenen = (hedef+'\n').encode() if hedef else b''
        if b != beklenen:
            print('Beklenti farkı', k, beklenen, b, flush=True)
        sonuc.append((b, beklenen))
    return sonuc


def karsilastir(a, x):
    assert len(a) == len(x) == len(KOMUTLAR)
    fark = [(k, av, xv, hedef) for (k, _), (av, hedef), (xv, _) in zip(KOMUTLAR, a, x)
            if av != xv or av != hedef]
    assert not fark, fark
    print('ARM64 ve x86_64', len(a), 'komut eşit', flush=True)


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='k116-') as td:
        kok = Path(td).resolve()
        cekirdek_derle(kok, sys.argv[1], CEKIRDEK)
        for arm in (True, False):
            veri = paket(kok, sys.argv[1], arm)
            kos(kok, veri, arm, 1)
            satirlar = kos(kok, veri, arm, 4)
            if arm:
                ilk = satirlar
            else:
                karsilastir(ilk, satirlar)
