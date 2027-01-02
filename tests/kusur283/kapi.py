"""İki seri kabuk, aynı UTF-8 çıktısı ve kapandıktan sonra bağımsız FAT okuması."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0, 'tests/kabuk259')
from gunluk import Console, HAZIR, SeriAkis, boot, derle, imajlar, kabuk_ac, sayac, veri_fat

D = Path(__file__).parent
ADET = {'liste': 2000, 'tam': 2046, 'fazla': 2047}
BUYUK = {ad: (b'a'*63+b'\n')*4096+b'z' for ad in ('duzen.txt', 'metin.txt', 'veri.bin')}
BEKLENEN = 'AG283\n2000\n2046\n-1\nSON\n0\n-116\n-116\n-116\nFD330\nSON283\n'


def kaynak():
    masa = Path('test/kullanici/masaustu.kem').read_text(encoding='utf-8')
    # Masaüstünün küçük bir ELF için gerekli olan işlevleri. İlk okumadan
    # gelen bir baytı değiştir, ikinci okumayı ve iki gerçek damgayı koru.
    def islev(ad):
        i = masa.index('işlev '+ad+'(')
        return masa[i:masa.index('\n}', i)+2]

    s = masa[masa.index('işlev belge_damga('):masa.index('işlev belge_baytlar(')]
    yer = 'değişken sonuc: tam64=sis_kapat(fd);'
    assert s.count(yer) == 1
    s = s.replace(yer, yer+'''
    eğer yol=="/ev/is/ayni.txt" {
        eğer değil degistir283(yol,"son") { ver -5; }
        eğer belge_damga(yol,is)!=damga { ver -11; }
    }
    eğer yol=="/ev/is/ilk.txt" { dizi_yaz(t.veri,0,98 olarak dtam8); }
    eğer yol=="/ev/is/orta.txt" { dizi_yaz(t.veri,16384,98 olarak dtam8); }
    eğer yol=="/ev/is/son.txt" { dizi_yaz(t.veri,t.boy-1,98 olarak dtam8); }
    ''')
    return '\n'.join([islev('masa_alt'), islev('belge_yazma_siniri'), islev('belge_tampon_birak'), s])


def kod():
    http = Path('runtime/kullanici/ortak/kem_http.kem').read_text(encoding='utf-8')
    i = http.index('işlev kh_bagla_bekle(')
    bekle = http[i:http.index('\n}', i)+2]
    bekle = bekle.replace('HttpUrl', 'tam64').replace('kh_bagla(u)', 'bagla283(u)')
    bekle = bekle.replace('sis_uyu(', 'bekle283(u,')
    return bekle+'\n'+(D/'konuk.kem.in').read_text(encoding='utf-8')+kaynak()


def oturum(q, komut, arm, say):
    assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
    sonuclar = []
    for ad in ['', *BUYUK]:
        once = say()
        b = komut('baslat kusur'+(' /ev/is/'+ad if ad else '')).decode('utf-8')
        n = say()-once
        print('ARM64' if arm else 'x86_64', ad or 'dizin', n, repr(b), flush=True)
        durum = komut('echo $?')
        assert durum == b'0\n', ('çıkış', durum, b)
        assert n > 0, ('sayaç', n)
        if not arm:
            b, adet = re.subn(r'\[kusur\.elf pid=[1-9][0-9]* cikis=0\]\n\Z', '', b)
            assert adet == 1, b
        assert b == (str(len(BUYUK[ad]))+'\n' if ad else BEKLENEN), b
        sonuclar.append(b)
    return sonuclar


def kos(w, pc=None):
    arm = pc is None
    w.mkdir()
    p = w/'kusur.kem'
    p.write_text(kod(), encoding='utf-8', newline='')
    derle('build/codegen', p, w/'kusur.elf', arm=arm)
    elf = {'kusur.elf': (w/'kusur.elf').read_bytes()}
    veri = {ad: {f'ç{i:04}.txt': b'' for i in range(n)} for ad, n in ADET.items()}
    belgeler = {ad+'.txt': b'a'*65537 for ad in ('es', 'ilk', 'orta', 'son')}
    belgeler['ham.bin'] = bytes(range(256))*256+b'\xff'
    belgeler['sifir.txt'] = b'a'*65536+b'\0'
    belgeler.update(BUYUK)
    ek, say = sayac(w)
    if arm:
        with kabuk_ac(w/'q', Path('build/kem_os.img'), dosyalar={'bin': elf, 'is': belgeler, **veri},
                      ek=['-no-reboot', *ek]) as (c, q, _):
            sonuc = oturum(q, c.komut, True, say)
            assert c.seri.read_bytes().count(b'ACILIS_ASAMA KABUK') == 1
        disk = w/'q/disk.img'
    else:
        for ad in ('k.elf', 'esp'):
            (w/ad).symlink_to((pc/ad).resolve())
        usb, nvme, sata = imajlar(w, elf, ek_dizinler={**veri, 'is': belgeler})
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
                  smp=1, qemu_ek=ek, ag_aygitlari=('-nic', 'none')) as (q, p, seri), seri.open('rb') as f:
            c = Console(w, q, p, seri)
            f.seek(0, 2)
            uart = SeriAkis(p, f)

            def komut(s):
                uart.gonder(s.encode()+b'\r')
                yanki, yanit = uart.bekle(HAZIR, 15).split(b'\n', 1)
                assert yanki.endswith(s.encode()), yanki
                return yanit[:-len(HAZIR)]

            sonuc = oturum(q, komut, False, say)
            c.expected = c.output()
            assert c.expected.count(c.marker) == 1
            c.shutdown()
        disk = w/'kem_os_usb.img'
    fat = veri_fat(disk)
    fat.verify_info()
    assert fat.get('/IS/ayni.txt') == b'son'
    for isim, icerik in belgeler.items():
        assert fat.get('/IS/'+isim) == icerik
    veri['liste']['ç1999.txt'] = b'son'
    for ad, sektor in zip(ADET, (251, 256, 257), strict=True):
        kok = '/'+ad.upper()
        assert len(fat.chain(fat.directory(fat.root)[ad.upper()][0])) == sektor*512
        tablo = fat.get(kok)
        assert set(tablo) == set(veri[ad]) | {'.', '..'}
        for isim, icerik in veri[ad].items():
            k, n, dizin = tablo[isim]
            assert not dizin and n == len(icerik) and (fat.chain(k)[:n] if k else b'') == icerik
    return sonuc


def eslik(arm, pc):
    assert arm == pc, ('mimari farkı', arm, pc)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='k283-') as td:
        w = Path(td).resolve()
        arm = kos(w/'arm')
        pc = kos(w/'pc', Path(sys.argv[1]))
        eslik(arm, pc)
    print('KUSUR283 OK', round(monotonic()-bas, 2))
