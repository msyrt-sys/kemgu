"""İki seri kabuk, aynı UTF-8 çıktısı ve kapandıktan sonra bağımsız FAT okuması."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from time import monotonic

sys.path.insert(0, 'tests/kabuk259')
from gunluk import Console, HAZIR, SeriAkis, boot, derle, imajlar, kabuk_ac, veri_fat

D = Path(__file__).parent
ADET = {'liste': 2000, 'tam': 2046, 'fazla': 2047}
BEKLENEN = '2000\n2046\n-1\nSON\nSON283\n'


def kod():
    return (D/'konuk.kem.in').read_text(encoding='utf-8')


def oturum(q, komut, arm):
    assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
    b = komut('baslat kusur').decode('utf-8')
    print('ARM64' if arm else 'x86_64', repr(b), flush=True)
    assert komut('echo $?') == b'0\n', b
    if not arm:
        b, n = re.subn(r'\[kusur\.elf pid=[1-9][0-9]* cikis=0\]\n\Z', '', b)
        assert n == 1, b
    assert b == BEKLENEN, b
    return b


def kos(w, pc=None):
    arm = pc is None
    w.mkdir()
    p = w/'kusur.kem'
    p.write_text(kod(), encoding='utf-8', newline='')
    derle('build/codegen', p, w/'kusur.elf', arm=arm)
    elf = {'kusur.elf': (w/'kusur.elf').read_bytes()}
    veri = {ad: {f'ç{i:04}.txt': b'' for i in range(n)} for ad, n in ADET.items()}
    if arm:
        with kabuk_ac(w/'q', Path('build/kem_os.img'), dosyalar={'bin': elf, **veri},
                      ek=['-no-reboot']) as (c, q, _):
            sonuc = oturum(q, c.komut, True)
            assert c.seri.read_bytes().count(b'ACILIS_ASAMA KABUK') == 1
        disk = w/'q/disk.img'
    else:
        for ad in ('k.elf', 'esp'):
            (w/ad).symlink_to((pc/ad).resolve())
        usb, nvme, sata = imajlar(w, elf, ek_dizinler=veri)
        with boot(w, usb[0], nvme, sata, klavye='ps2', seri_stdio=True,
                  smp=1, ag_aygitlari=('-nic', 'none')) as (q, p, seri), seri.open('rb') as f:
            c = Console(w, q, p, seri)
            f.seek(0, 2)
            uart = SeriAkis(p, f)

            def komut(s):
                uart.gonder(s.encode()+b'\r')
                yanki, yanit = uart.bekle(HAZIR, 15).split(b'\n', 1)
                assert yanki.endswith(s.encode()), yanki
                return yanit[:-len(HAZIR)]

            sonuc = oturum(q, komut, False)
            c.expected = c.output()
            assert c.expected.count(c.marker) == 1
            c.shutdown()
        disk = w/'kem_os_usb.img'
    fat = veri_fat(disk)
    fat.verify_info()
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


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='k283-') as td:
        w = Path(td).resolve()
        arm = kos(w/'arm')
        pc = kos(w/'pc', Path(sys.argv[1]))
        assert arm == pc
    print('KUSUR283 OK', round(monotonic()-bas, 2))
