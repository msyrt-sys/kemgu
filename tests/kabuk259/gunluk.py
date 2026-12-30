"""İki seri kabukta aynı günlük işler. Komut yankısı hiçbir zaman yanıt sayılmaz."""
import argparse
import os
import re
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path[:0] = 'tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex'.split()
from ag_es import ES_IP, KONUK_IP, EthernetEs
from dalga31_arm_parite_kahin import MAC, cerceve, yanit
from arm_ramfb_kahin import kabuk_ac
from dalga12_kahin import Console, boot
from seri_akis import SeriAkis
from surec_elf import derle
from surec_imaj import imajlar
from arm_kabuk_parite import ISTEM
from dalga43_arm import veri_fat
from dalga43_surec import CEKIRDEK, cekirdek_derle

HAZIR = b'KABUK_HAZIR\n'
SATIRLAR = ['İzmir mavi', 'Ankara gri', 'İzmir yeşil']
METIN = '\n'.join(SATIRLAR)
ARAMA = ['aaba', 'aba', 'abax', 'ab', 'abaaba', 'çığ', 'a.b', '']
VERI = {
    'ara.txt': ('\n'.join(ARAMA)+'\n').encode(),
    'bos.txt': b'',
    'boz.txt': b'abc\x00def\n',
    'bayt.txt': b'a\xffb\n',
    'dns.txt': b'gun.test A 192.0.2.7\n',
    'ic.ks': b'echo $#:$1:$2\n',
    'dis.ks': b'echo bas:$1\ncalistir -e veri/ic.ks $2 son\necho bit:$1\n',
    'iken.ks': ('ayarla DEVAM=evet\niken kosul $DEVAM = evet\n'
                'için R içinde çay süt { echo $R }\nayarla DEVAM=hayir\nson\necho $DEVAM\n').encode(),
    'kod.ks': b'echo once\nbaslat grep -z x < liste\necho yanlis\n',
    'don.ks': b'islev karar {\ndon 9\n}\nkarar\n',
    'yol.ks': b'baslat grep -n ^Ankara < $1 > secim\ncat secim\n',
    'renk.txt': (METIN+'\n').encode(),
    'sec.ks': 'ayarla RENK=$1\neğer koşul $RENK = mavi\necho deniz\ndeğilse\necho kara\nson\n'.encode(),
    'say.ks': 'için ad içinde bir iki üç { echo $ad }\n'.encode(),
    'hata.ks': b'echo bas\ncd /yok259\necho bitis\n',
    'is.ks': b'islev sec {\nyerel X=$1\necho $X\ndon 7\necho yanlis\n}\n',
    'eksik.ks': 'echo yanlis\neğer koşul 1 = 1\n'.encode(),
}
# Beklentiler bağımsız hesaplanır. Örnek: python3 -c 'print(len("çığ\n".encode()))'
ISLER = [
    ('iş başlat', ('isler', ''), ('baslat hesap uzun surekli &', 'pid=1')),
    ('iş sonlandır', ('sonlandir %1', ''), ('bekle %1', '[hesap.elf pid=1 SONLANDIRILDI: sonlandir (kullanici)]')),
    ('çıkış durumu', ('echo $?', '143'), ('ps', ''), ('isler', '')),
    ('olmayan iş', ('bekle 1', 'HATA pid bulunamadi'), ('echo $?', '1')),
    ('çalışma dizini', ('cd /ev', ''), ('mkdir gun', ''), ('cd gun', ''), ('pwd', '/ev/gun')),
    ('not yaz', ('yaz not.txt öğle', ''), ('cat not.txt', 'öğle')),
    ('üzerine yazma', ('yaz not.txt eski', 'HATA var'), ('cat not.txt', 'öğle')),
    ('kopyala', ('cp not.txt iki.txt', ''), ('cat iki.txt', 'öğle')),
    ('taşı', ('mv iki.txt bir.txt', ''), ('cat iki.txt', 'HATA bulunamadi')),
    ('joker', ('echo *.txt', 'bir.txt not.txt'), ('cat *.txt', 'öğle\nöğle')),
    ('sil', ('sil bir.txt', ''), ('cat bir.txt', 'HATA bulunamadi'), ('cd ..', '')),
    ('çıktı yönlendir', ('echo bir > liste', ''), ('cat liste', 'bir')),
    ('sona ekle', ('echo iki >> liste', ''), ('cat liste', 'bir\niki')),
    ('girdi yönlendir', ('wc -l < liste', '2')),
    ('bayt say', ('echo çığ | wc -c', str(len('çığ\n'.encode())))),
    ('sözcük say', ('cat veri/renk.txt | wc -w', str(len(METIN.split())))),
    ('baştan al', ('baslat head -n 2 < veri/renk.txt', '\n'.join(SATIRLAR[:2]))),
    ('sondan al', ('baslat tail -n 2 < veri/renk.txt', '\n'.join(SATIRLAR[-2:]))),
    ('numaralı ara', ('baslat grep -n ^İzmir < veri/renk.txt', '1:İzmir mavi\n3:İzmir yeşil')),
    ('ters ara', ('baslat grep -v İzmir < veri/renk.txt', 'Ankara gri')),
    ('boruda ara', ('cat veri/renk.txt | baslat grep İzmir | wc -l', '2')),
    ('eşleşme yok', ('baslat grep Van < veri/renk.txt', ''), ('echo $?', '1')),
    ('hatalı desen', ('baslat grep [ < liste', 'HATA grep desen'), ('echo $?', '2')),
    ('boru hatası', ('echo x | eksik259 | cat', 'HATA boru komutu bilinmiyor')),
    ('hata yönlendir', ('wc yok259 2> tani', ''), ('echo $?', '2'), ('cat tani', 'HATA wc dosya')),
    ('eksik dosya',
     ('baslat head -n x < liste', 'HATA head [-n adet] [dosya]'),
     ('baslat tail -n 16385 < liste', 'HATA tail [-n 0..16384] [dosya]'),
     ('baslat head yok259 < liste', 'HATA head Dosya açılamadı. Girdi yolunu ve okuma iznini denetleyin.'),
     ('baslat tail -n 1 yok259 < liste', 'HATA tail Dosya açılamadı. Girdi yolunu ve okuma iznini denetleyin.')),
    ('yanlış seçenek',
     ('baslat grep -n < liste', 'HATA grep Arama deseni eksik. grep [-niv] desen [dosya] yazın.'),
     ('baslat grep -z mavi < liste', 'HATA grep Bilinmeyen seçenek. -n, -i veya -v kullanın.')),
    ('değişken', ('ayarla X=İstanbul', ''), ('echo "$X ili"', 'İstanbul ili')),
    ('koşul doğru', ('calistir -e veri/sec.ks mavi', 'deniz')),
    ('koşul yanlış', ('calistir -e veri/sec.ks gri', 'kara')),
    ('döngü', ('calistir veri/say.ks', 'bir\niki\nüç')),
    ('ilk hatada dur', ('calistir -e veri/hata.ks', 'bas\nHATA betik satir 2: bulunamadi'), ('echo $?', '1')),
    ('hata sonrası devam', ('calistir veri/hata.ks', 'bas\nHATA betik satir 2: bulunamadi\nbitis'), ('echo $?', '0')),
    ('ön denetim', ('calistir veri/eksik.ks', 'HATA betik satir 2: betik son eksik')),
    ('işlev', ('kaynak veri/is.ks', ''), ('sec yaz', 'yaz'), ('echo $?', '7'), ('echo $X', 'İstanbul')),
    ('kısa devre', ('kosul 1 = 2 && echo yanlis || echo dogru', 'dogru')),
    ('ağ ayarı', ('ag ayarla 192.0.2.2/24 0.0.0.0', 'AG AYAR OK')),
    ('DNS önbelleği', ('ag dns temizle', 'DNS ONBELLEK BOS')),
    ('DNS geçersiz adres', ('ag dns tcp 224.0.0.1', 'HATA ag dns tcp <IPv4|kapat>')),
    ('DNS ayarını geri al', ('ag dns tcp 192.0.2.100', 'DNS TCP 192.0.2.100'), ('ag dns tcp kapat', 'DNS TCP KAPALI')),
]


BETIK = [
    ('calistir -e veri/dis.ks ağaç göl', 'bas:ağaç\n2:göl:son\nbit:ağaç'),
    ('calistir -e veri/iken.ks', 'çay\nsüt\nhayir'),
    ('calistir veri/don.ks', ''),
    ('echo $?', '9'),
    ('calistir -e veri/kod.ks', 'once\nHATA grep Bilinmeyen seçenek. -n, -i veya -v kullanın.\nHATA betik satir 2: betik cikis 2'),
    ('echo $?', '2'),
    ('calistir -e veri/yol.ks veri/renk.txt', '2:Ankara gri'),
    ('echo $?', '0'),
]


def sayac(w):
    # Dalga 115 eklentisinde sıfırıncı kova diğer adresler içindir.
    from surec_elf import PENCERE, HEAP
    yol = w/'say'
    yol.write_bytes(struct.pack('=6Q', 0, 0, 0, PENCERE, HEAP, 0))
    so = w/'say.so'
    subprocess.run(['cc', '-shared', '-O2', '-Wall', '-Werror', '-fPIC',
                    'tests/qemu/say115.c', '-o', so], check=True)

    def oku():
        return struct.unpack('=6Q', yol.read_bytes())[-1]

    return ['-plugin', f'{so},yol={yol}'], oku


def dns(es, komut):
    # Dışa çıkışı olmayan iki yerel Unix soketi arasında DNS paketini denetle.
    assert komut('ag dns sunucu /ev/veri/dns.txt') == b'DNS SUNUCU KAYIT 1\n'
    for no, ad in enumerate((b'gun', b'yok'), 1):
        soru = bytes([len(ad)]) + ad + b'\x04test\0' + struct.pack('!HH', 1, 1)
        istek = struct.pack('!6H', no, 0x100, 1, 0, 0, 0) + soru
        cerceve(es, MAC, ES_IP, KONUK_IP, 53000, 53, istek)
        paket = yanit(es, 53, 53000)
        assert (paket.ip_kaynak, paket.ip_hedef) == (KONUK_IP, ES_IP)
        var = ad == b'gun'
        bas = struct.pack('!6H', no, 0x8500 if var else 0x8503, 1, int(var), 0, 0)
        kayit = struct.pack('!HHHIH4B', 0xc00c, 1, 1, 60, 4, 192, 0, 2, 7)
        assert paket.yuk[8:] == bas + soru + (kayit if var else b''), paket.yuk.hex()
    assert komut('ag dns sunucu kapat') == b'DNS SUNUCU KAPALI\n'


def oturum(mimari, komut, say, es):
    assert len({s[0] for s in ISLER}) == len(ISLER) == 40
    hatalar = []
    for no, (ad, *adimlar) in enumerate(ISLER, 1):
        once = say()
        for satir, hedef in adimlar:
            b = komut(satir)
            beklenen = (hedef+'\n').encode() if hedef else b''
            if b != beklenen:
                hatalar.append(no)
                print(mimari, no, ad, satir, 'beklenen', beklenen, 'gelen', b, flush=True)
        adet = say()-once
        if adet:
            print('ELF', mimari, no, adet, ad)
    print(mimari, 40-len(set(hatalar)), '/ 40', flush=True)
    assert komut('echo bir | baslat /ev/bin/wc.elf -c') == b'HATA gecersiz program adi\n'
    dns(es, komut)
    for satir, beklenen in (
            ('echo İzmir mavi > renk.txt', b''),
            ('echo Ankara gri >> renk.txt', b''),
            ('baslat grep -n ^İzmir < renk.txt', '1:İzmir mavi\n'.encode()),
            ('echo $?', b'0\n'),
            ('cat renk.txt | baslat grep İzmir | wc -l', b'1\n')):
        b = komut(satir)
        assert b == beklenen, (mimari, satir, b)
    print(mimari, 'DNS A ve NXDOMAIN doğru')
    for i, (satir, hedef) in enumerate(BETIK, 1):
        b = komut(satir)
        if b != ((hedef+'\n').encode() if hedef else b''):
            print(mimari, 'betik', i, satir, hedef, b, flush=True)
            hatalar.append(f'betik {i}')
    print(mimari, 'betik', len(BETIK)-sum(isinstance(x, str) for x in hatalar), '/', len(BETIK))
    # Aynı girdi için bağımsız düzenli ifade kâhini. Boş satır da sayılır.
    desenler = ('aba', '^aba', 'aba$', '^aba$', '^$', 'a.b', 'a[ab]a', 'a+b', 'çığ', 'a{2}')
    for desen in desenler:
        b = komut(f'baslat grep -n {desen} < veri/ara.txt')
        hedef = ''.join(f'{i}:{satir}\n' for i, satir in enumerate(ARAMA, 1) if re.search(desen, satir))
        assert b == hedef.encode(), (mimari, desen, b, hedef)
        assert komut('echo $?') == (b'0\n' if hedef else b'1\n')
    assert komut('baslat grep abc < veri/boz.txt') == 'HATA grep Girdide NUL var. Arama için metin dosyası seçin.\n'.encode()
    assert komut('echo $?') == b'2\n'
    assert komut('baslat grep � < veri/bayt.txt') == b'a\xffb\n'
    assert komut('baslat grep abc < veri/bos.txt') == b''
    assert komut('echo $?') == b'1\n'
    assert komut('baslat grep -i ANKARA < veri/renk.txt') == b'Ankara gri\n'
    assert komut('baslat grep -n ^ < veri/ara.txt') == ''.join(
        f'{i}:{satir}\n' for i, satir in enumerate(ARAMA, 1)).encode()
    print(mimari, 'arama', len(desenler)+5, 'geçti')
    return hatalar


def tuslar(mimari, gonder, incele):
    # PL011'in satır düzenleyicisi yalnız geri silme ve Ctrl+C alır.
    # İki uçta da aynı UTF-8 karakterler, ASCII düzeltme ve iptal.
    dizi = [
        ('echo ÇĞİÖŞÜçğıöşüx\x7f', 'ÇĞİÖŞÜçğıöşü'),
        ('echo hatali\x03', '^C'),
        ('echo $?', '130'),
    ]
    if mimari == 'x86_64':
        dizi += [
            ('echo ağaçş\x7f', 'ağaç'),
            ('echo aç\x1b[Dğa', 'ağaç'),
            ('echo çizgi eski', 'çizgi eski'),
            ('echo çizgi yeni', 'çizgi yeni'),
            ('\x1b[A', 'çizgi yeni'),
            ('\x12çizgi\x12', 'çizgi eski'),
            ('echo kesX\x1b[D\x0b', 'kes'),
            ('ech\t tamam', 'tamam'),
            ('cat veri/ren\t', METIN),
            ('echo sözcük | baslat gre\t sözcük', 'sözcük'),
            ('baslat < liste', 'HATA baslat <ad> [arguman]'),
            ('gecmis ara', 'HATA gecmis ara <metin>'),
            ('echo $?', '1'),
            ('echo sifir', 'sifir'),
            ('!999', 'HATA gecmis numarasi yok'),
            ('echo $?', '1'),
            ('echo yeniden', 'yeniden'),
            ('!-1', 'yeniden'),
            ('geçmiş ara yok259zz', 'HATA gecmis eslesme yok'),
            ('echo $?', '1'),
            ('kosul 1 = 2', ''),
            ('gecmis ara çizgi yeni', None),
            ('echo $?', '0'),
        ]
    hata = []
    for i, (tus, hedef) in enumerate(dizi, 1):
        b = gonder(tus)
        if hedef is None:
            if re.fullmatch(rb'[1-9][0-9]* echo '+ 'çizgi yeni'.encode()+rb'\n', b):
                continue
        elif b == ((hedef+'\n').encode() if hedef else b''):
            continue
        print(mimari, 'tuş', i, repr(tus), hedef, b, flush=True)
        hata.append(f'tuş {i}')
    print(mimari, 'tuş', len(dizi)-len(hata), '/', len(dizi))
    if incele:
        for tus in ['echo çizgi eski', 'echo çizgi yeni', '\x1b[A', '\x12çizgi\x12',
                    'echo kesX\x1b[D\x0b', 'ech\t tamam', 'echo ağaçş\x7f',
                    'geçmiş ara çizgi', '!999', 'echo $?', 'grep -n ^İzmir < veri/renk.txt',
                    'baslat head yok259 2> err', 'cat err']:
            print('İNCELE', mimari, repr(tus), gonder(tus))
    return hata


def kos(w, arm, pc, olc, incele, es):
    ek, say = sayac(w) if olc else ([], lambda: 0)
    mimari = 'arm64' if arm else 'x86_64'
    elf = {}
    for ad in ('hesap', 'echo', 'kedi', 'wc', 'grep', 'head', 'tail'):
        yol = w/(ad+'.elf')
        derle('build/codegen', Path('test/kullanici')/(ad+'.kem'), yol, arm=arm)
        elf[yol.name] = yol.read_bytes()
    kart = 'virtio-net-device' if arm else 'e1000'
    ag = ('-netdev', es.qemu_netdev(), '-device', kart+',netdev=n0,mac='+MAC.hex(':'))
    if arm:
        with kabuk_ac(w/'q', Path('build/kem_os.img'), dosyalar={'bin': elf, 'veri': VERI},
                      ag=ag, ek=['-no-reboot', *ek]) as (c, q, _):
            assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
            hatalar = oturum(mimari, c.komut, say, es)

            def gonder(tus):
                c.yaz(tus.encode()+(b'' if tus.endswith('\x03') else b'\n'))
                b = c.bekle(ISTEM)[:-len(ISTEM)]
                return b[-3:] if tus.endswith('\x03') else b.split(b'\n', 1)[1]

            hatalar.extend(tuslar(mimari, gonder, incele))
        disk = w/'q/disk.img'
    else:
        if pc:
            for ad in ('k.elf', 'esp'):
                (w/ad).symlink_to((pc/ad).resolve())
        else:
            cekirdek_derle(w, 'build/codegen', CEKIRDEK)
        usb, nvme, sata = imajlar(w, elf, dosyalar=VERI)
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True, smp=1,
                  ag_aygitlari=ag, qemu_ek=ek) as (q, p, seri), seri.open('rb') as f:
            c = Console(w, q, p, seri)
            f.seek(0, 2)
            uart = SeriAkis(p, f)

            def komut(s):
                uart.gonder(s.encode()+b'\r')
                b = uart.bekle(HAZIR, 10)
                yanki, yanit = b.split(b'\n', 1)
                assert yanki.endswith(s.encode()), (s, yanki[-120:])
                return yanit[:-len(HAZIR)]

            assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
            hatalar = oturum(mimari, komut, say, es)

            def gonder(tus):
                uart.gonder(tus.encode()+(b'' if tus.endswith('\x03') else b'\r'))
                b = uart.bekle(HAZIR, 10)[:-len(HAZIR)]
                if tus.startswith('\x12'):
                    assert "ara 'çizgi': echo çizgi eski".encode() in b, b
                return b[-3:] if tus.endswith('\x03') else b.split(b'\n', 1)[1]

            hatalar.extend(tuslar(mimari, gonder, incele))
            c.expected = c.output()
            c.shutdown()
        disk = w/'kem_os_usb.img'
    if olc:
        assert say() > 0, mimari
    fat = veri_fat(disk)
    fat.verify_info()
    assert fat.get('/renk.txt') == ('\n'.join(SATIRLAR[:2])+'\n').encode()
    assert fat.get('/secim') == b'2:Ankara gri\n'
    assert fat.get('/tani') == b'HATA wc dosya\n'
    assert fat.get('/liste') == b'bir\niki\n'
    assert fat.get('/gun/not.txt') == 'öğle'.encode()
    return hatalar


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    p = argparse.ArgumentParser()
    p.add_argument('--pc', type=Path)
    p.add_argument('--olc', action='store_true')
    p.add_argument('--incele', action='store_true')
    a = p.parse_args()
    if a.pc and not a.pc.resolve().is_relative_to(Path('build').resolve()):
        p.error('Çekirdek build altında olmalı')
    os.environ.update(KEMGU_HIZLANDIRICI='tcg', KEMGU_ELF_ONBELLEK='1')
    bas = monotonic()
    fark = []
    for arm in (True, False):
        with TemporaryDirectory(dir='build', prefix='k259-') as td:
            with EthernetEs(dizin=Path(td).resolve()) as es:
                fark.extend(kos(Path(td).resolve(), arm, a.pc, a.olc, a.incele, es))
    assert not fark, fark
    print('KABUK259 OK', round(monotonic()-bas, 2), 'sn')
