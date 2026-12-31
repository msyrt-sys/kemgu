"""Gerçek ELF yükleyicisi, kesmeler ve iki işlemcide süreç yalıtımı."""
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from arm_ramfb_kahin import kabuk_ac
from dalga12_kahin import boot, Console
from imaj197 import bagla
from kabuk100 import seri_komut
from seri_akis import SeriAkis
from smp_kahin import sayac, semboller
from surec_elf import CODEGEN, LD_BAYRAKLARI, BAGLAYICI, arac, derle, yuklemeyi_denetle
from surec_imaj import imajlar

D = Path(__file__).parent
ARM = Path('build/kem_os.img')


def cocuk(w, arm, kim):
    # İki yarı ve her yazmaç ayrı değer alır. Karşılaştırma SIMD kullanmaz.
    yol = D/('arm.S' if arm else 'pc.S')
    s = yol.read_text(encoding='utf-8')
    n = 32 if arm else 16
    desen = [kim * 0x1111111111111111 + i * 0x0102030405060708 for i in range(2*n)]
    if arm:
        yukle = [f'ldr q{i}, [x19, #{16*i}]' for i in range(n)]
        sakla = [f'str q{i}, [sp, #{16*i}]' for i in range(n)]
    else:
        yukle = [f'movdqa {16*i}(%r12), %xmm{i}' for i in range(n)]
        sakla = [f'movdqa %xmm{i}, {16*i}(%rsp)' for i in range(n)]
    for ad, satir in [('YUKLE', yukle), ('SAKLA', sakla), ('DESEN', [f'.quad {v}' for v in desen])]:
        assert s.count('@'+ad+'@') == 1
        s = s.replace('@'+ad+'@', '\n    '.join(satir))
    asm = w/f'c{kim}.S'
    asm.write_text(s, encoding='utf-8', newline='')
    hedef = 'aarch64-unknown-none' if arm else 'x86_64-unknown-none'
    nesne, elf = asm.with_suffix('.o'), asm.with_suffix('.elf')
    subprocess.run([arac('clang'), '-target', hedef, f'-DKIM={kim}', '-c', asm, '-o', nesne], check=True)
    subprocess.run([arac('ld.lld'), *LD_BAYRAKLARI, '-T', BAGLAYICI, '-o', elf, nesne], check=True)
    yuklemeyi_denetle(elf, arm)
    return elf.read_bytes()


def hazirla(w, arm):
    s = (D/'ebeveyn.kem.in').read_text(encoding='utf-8')
    p = w/'vektor.kem'
    p.write_text(s if arm else s.replace('/ev/', '/diskler/usb0p2/'), encoding='utf-8', newline='')
    elf = p.with_suffix('.elf')
    derle(CODEGEN, p, elf, arm=arm)
    return {elf.name: elf.read_bytes(), 'a.elf': cocuk(w, arm, 1), 'b.elf': cocuk(w, arm, 2)}


def arm_kos(w, dosyalar, img=ARM, cpu=2):
    with kabuk_ac(w, img, dosyalar={'bin': dosyalar}, ek=('-no-reboot', '-smp', str(cpu))) as (c, q, _):
        assert len(q.call('query-cpus-fast')) == cpu
        sim = semboller(img.with_suffix('.elf'))
        assert max(1, sayac(q, w, sim['kas_adet'])) == cpu
        ham = c.komut('baslat vektor', sure=20)
        sonuc = int(c.komut('sonuc'))
        print('ARM', cpu, ham, sonuc, flush=True)
        assert sayac(q, w, sim['ael_dolu']) == 0
        if sonuc == 0:
            assert ham == b'VEKTOR205 10\n'
        return sonuc


def pc_kos(w, dosyalar, pc):
    w.mkdir()
    for ad in ('k.elf', 'esp'):
        (w/ad).symlink_to((pc/ad).resolve())
    usb, nvme, sata = imajlar(w, dosyalar)
    with boot(w, usb[0], nvme, sata, smp=2, klavye='ps2', seri_stdio=True,
              ag_aygitlari=('-nic', 'user,model=e1000,restrict=on,ipv6=off')) as (q, p, seri), seri.open('rb') as f:
        c = Console(w, q, p, seri)
        assert len(q.call('query-cpus-fast')) == 2
        f.seek(0, 2)
        ham = seri_komut(SeriAkis(p, f), 'calistir /diskler/usb0p2/bin/vektor.elf')
        print('PC', ham, flush=True)
        m = re.fullmatch(rb'\n(VEKTOR205 10\n)?\[vektor.elf pid=\d+ cikis=(\d+)\]\nKABUK_HAZIR\n', ham)
        assert m and (m[1] is not None) == (int(m[2]) == 0), ham
        c.expected = c.output()
        c.shutdown()
        return int(m[2])


def dene(ad):
    bas = monotonic()
    with TemporaryDirectory(dir='build', prefix='v205-') as td:
        w = Path(td).resolve()
        arm = ad == 'arm'
        elf = hazirla(w, arm)
        if arm:
            for cpu in (1, 2):
                assert arm_kos(w/str(cpu), elf, cpu=cpu) == 0
        else:
            bagla(w/'pc')
            assert ad == 'pc' and pc_kos(w/'q', elf, w/'pc') == 0
    print('VEKTOR205 OK', ad, round(monotonic()-bas, 2), 'sn')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    dene(sys.argv[1])
