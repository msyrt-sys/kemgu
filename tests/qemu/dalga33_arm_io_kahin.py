"""ARM 9P konak verisini ve EL0 bekle_coklu zamanını gerçek QEMU'da ölçer."""
from pathlib import Path
from stat import S_IMODE
import subprocess
from time import monotonic
from traceback import print_exc

from ag_arm_derle import derle
from arm_deney_derle import deney_derle
from arm_kabuk_parite import ArmKabuk, ISTEM
from bekle import bekle
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, ESP, gpt
from dalga33_9p_kahin import nitelik, zamanla
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat


def disk_yap(w):
    esp, veri, disk = (w / n for n in ('esp.fat', 'veri.fat', 'disk.img'))
    dosyali_fat(esp, {})
    dosyali_fat(veri, {'veri': {'GIRDI.TXT': b'FAT ARM\n'}})
    gpt(disk, [(esp, 0, ESP), (veri, 0, DATA)])
    return disk


def argv(imaj, disk, ek=()):
    return komut(['-display', 'none', '-kernel', str(imaj), '-monitor', 'none',
                  '-nic', 'none', '-global', 'virtio-mmio.force-legacy=false',
                  '-drive', f'file={disk},format=raw,if=none,id=d0',
                  '-device', 'virtio-blk-device,drive=d0', *ek, '-serial', 'stdio'])


def paylasim(w, imaj, disk):
    dizin = w / 'konak'
    dizin.mkdir()
    (dizin / 'alt').mkdir()
    (dizin / 'alt' / 'kayit.txt').write_bytes(b'konak-9p-arm\n')
    (dizin / 'gecici.txt').write_bytes(b'sil')
    seri = w / 'p9-seri'
    ek = ('-fsdev', f'local,id=d33,path={dizin},security_model=none',
          '-device', 'virtio-9p-device,fsdev=d33,mount_tag=ortak')
    with seri.open('wb') as f, qemu_ac(argv(imaj, disk, ek), stdin=subprocess.PIPE, stdout=f) as p:
        c = ArmKabuk(seri, p)
        c.bekle(ISTEM)
        c.komut('bagla 9p yok /paylasim', b'HATA 9p etiket bulunamadi\n')
        c.komut('bagla 9p ortak /paylasim', b'')
        assert set(c.komut('ls /paylasim').splitlines()) == {b'alt/', b'gecici.txt'}
        c.komut('cd /paylasim/alt', b'')
        c.komut('cat kayit.txt', (dizin / 'alt' / 'kayit.txt').read_bytes())
        c.komut('yaz yeni.txt bir-iki-uc', b'')
        c.komut('mv yeni.txt /ev/yeni.txt', b'HATA 9p farkli baglama noktasi\n')
        c.komut('mv yeni.txt son.txt', b'')
        hedef = dizin / 'alt' / 'son.txt'
        zamanla(hedef)
        c.komut('stat son.txt', nitelik(hedef))
        c.komut('kip 640 son.txt', b'')
        assert S_IMODE(hedef.stat().st_mode) == 0o640
        c.komut('dokun 1700000123 son.txt', b'')
        assert hedef.stat().st_mtime_ns == 1_700_000_123_000_000_000
        assert hedef.stat().st_atime_ns == 1_600_000_000_123_456_789
        c.komut('stat son.txt', nitelik(hedef))
        c.komut('stat bulunmayan.txt', b'HATA 9p yolun tamami bulunamadi\n')
        c.komut('dokun -1 son.txt', b'HATA gecersiz unix saniyesi\n')
        c.komut('sil /paylasim/gecici.txt', b'')
        assert (dizin / 'alt' / 'son.txt').read_bytes() == b'bir-iki-uc'
        assert not (dizin / 'alt' / 'yeni.txt').exists()
        assert not (dizin / 'gecici.txt').exists()
        c.komut('ayir /paylasim', b'')
        c.komut('cat /paylasim/alt/kayit.txt', b'HATA 9p bagli degil\n')
        c.komut('bagla 9p ortak /paylasim', b'')
        c.komut('cat /paylasim/alt/son.txt', b'bir-iki-uc\n')
        c.komut('ayir /paylasim', b'')
    print('ARM 9P OK konak baytları, yanlış etiket ve yeniden bağlama', flush=True)


def poll(w, imaj, disk):
    seri = w / 'poll-seri'
    with seri.open('wb') as f, qemu_ac(argv(imaj, disk), stdin=subprocess.PIPE, stdout=f) as p:
        c = ArmKabuk(seri, p)
        c.bekle(b'BEKLE\n')
        ilk = monotonic()
        c.bekle(b'GIRIN\n')
        sure = monotonic() - ilk
        assert .09 < sure < 1.5, sure
        c.yaz(b'Q')
        son = bekle('EL0 poll sonucu', seri.read_bytes, lambda b: b'ARM POLL ' in b and b.endswith(b'\n'),
                    sure=6, surec=p)
        assert son.endswith(b'ARM POLL 0\n'), son
    print(f'ARM POLL OK iki UDP eşi, boru, PL011, geçersiz maske, kapalı FD ve zaman aşımı ({sure:.3f} sn)', flush=True)


def kos(w, ad):
    mmio = derle(w / 'cekirdek', Path('build') / ad, Path('build/kem_os_comb.kem'))
    deneme = w / 'deney'
    deneme.mkdir()
    el0 = deney_derle(deneme, 'dalga33_arm_poll_konuk.kem', derleyici=Path('build') / ad)
    disk = disk_yap(w)
    paylasim(w, mmio, disk)
    poll(w, el0, disk)


if __name__ == '__main__':
    hatalar = []
    for ad in ('kemgu', 'codegen'):
        try:
            with calisma_dizini(prefix=f'd33-arm-io-{ad}-') as w:
                kos(Path(w), ad)
        except (AssertionError, RuntimeError, subprocess.CalledProcessError, TimeoutError) as e:
            print_exc()
            hatalar.append((ad, str(e)))
    assert not hatalar, hatalar
