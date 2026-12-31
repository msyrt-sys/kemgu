"""ARM virt RAMFB'yi PL011 çıktısı ve bağımsız PSF pikselleriyle ölç."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import subprocess
from time import monotonic_ns

from ag_arm_derle import derle
from arm_kabuk_parite import ArmKabuk, ISTEM
from bekle import bekle, konuk_izle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import Qmp
from psf_kahin import font_yukle, glif_ciz, karsilastir, screendump
from qemu_arm import komut, qemu_ac
from surec_imaj import dosyali_fat


@contextmanager
def kabuk_ac(w, imaj, aygit=False, *, dosyalar=None, bolumler=(), ek=(), disk=None, salt_okunur=False,
             ag=('-nic', 'none'), firmware=None, isaret=ISTEM, acilista=None, erken=b''):
    w.mkdir()
    if disk is None:
        esp, veri, disk = (w / ad for ad in ('esp.fat', 'veri.fat', 'disk.img'))
        dosyali_fat(esp, {})
        dosyali_fat(veri, dosyalar or {})
        gpt(disk, [(esp, 0, ESP), (veri, 0, DATA), *bolumler])
    soket = w/'qmp'
    seri = w/'seri'
    salt = ',readonly=on' if salt_okunur else ''
    giris = ['-kernel', str(imaj)] if firmware is None else ['-bios', str(firmware), '-machine', 'acpi=off']
    argv = komut(['-display', 'none', *giris, '-monitor', 'none',
                  '-qmp', f'unix:{soket},server=on,wait=off', *ag,
                  '-global', 'virtio-mmio.force-legacy=false',
                  '-drive', f'file={disk},format=raw,if=none,id=d0{salt}',
                  '-device', 'virtio-blk-device,drive=d0', '-serial', 'stdio',
                  *(['-device', 'ramfb'] if aygit else []), *ek])
    if acilista is not None:
        argv.append('-S')
    with seri.open('wb') as f:
        bas = monotonic_ns()
        with qemu_ac(argv, stdin=subprocess.PIPE, stdout=f) as p:
            c = ArmKabuk(seri, p)
            if erken:   # istemden önce yazılan satır; `isaret` onun yankısını da içermelidir
                bekle('ACILIS_ASAMA KABUK', seri.read_bytes, lambda x: b'ACILIS_ASAMA KABUK' in x, sure=30, surec=p, bildirim=seri)
                c.yaz(erken)
            if acilista is None:
                c.bekle(isaret)
                olcum = (monotonic_ns()-bas)/1e6
            with qmp_baglan(soket, p) as sock, sock.makefile('wb', buffering=0) as fw, sock.makefile('rb') as fr:
                q = Qmp(fw, fr)
                if acilista is not None:
                    acilista(q)
                    q.call('cont')
                    c.bekle(isaret)
                    olcum = (monotonic_ns()-bas)/1e6
                # Başlangıç hızının ölçümüne QMP sorgusunu katma.
                # Ekransız disk deneylerinde de aynı vCPU ve PL011 çalışıyor.
                konuk_izle(p, q.call, seri)
                yield c, q, olcum


def piksel_denetle(w, q, yazi, olcek):
    gen, yuk, pc = screendump(q.f, w/'ramfb.ppm', q.response)
    assert (gen, yuk) == (640, 400), (gen, yuk)
    sutun = gen // olcek
    beklenen = [0] * (sutun * 48)
    font = font_yukle()
    satirlar = (f'kemgu> echo {yazi}', yazi, 'kemgu> ')
    for satir, xs in enumerate(satirlar):
        for x, harf in enumerate(xs):
            glif_ciz(beklenen, sutun, 48, font, x*8, satir*16, ord(harf), 0xFFFFFF, 0)
    if olcek == 2:
        beklenen = [beklenen[y//2*sutun + x//2] for y in range(96) for x in range(gen)]
    boy = len(beklenen)*3
    assert karsilastir(pc[:boy], beklenen, gen) == (0, None)
    assert not any(pc[boy:])


def kos(w, imaj, aygit):
    with kabuk_ac(w, imaj, aygit) as (c, q, _):
        yazi = 'Ağaç ve İş'
        c.komut(f'echo {yazi}', (yazi+'\n').encode())
        if aygit:
            piksel_denetle(w, q, yazi, 1)
            c.komut('ekran olcek 3', b'HATA ekran olcek 1|2\n')
            c.komut('ekran olcek 2', b'')
            c.komut(f'echo {yazi}', (yazi+'\n').encode())
            piksel_denetle(w, q, yazi, 2)
        else:
            c.komut('ekran olcek 2', b'HATA ramfb yok\n')
            agac = q.call('human-monitor-command', {'command-line': 'info qtree'})
            assert 'dev: ramfb' not in agac
    print('ARM RAMFB OK' if aygit else 'ARM RAMFB YOK: PL011 OK', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    a = p.parse_args()
    with calisma_dizini(prefix='arm-ramfb-') as dizin:
        w = Path(dizin)
        d = 'codegen'
        imaj = derle(w/d, Path('build')/d, Path('build/kem_os_comb.kem'))
        kos(w/f'{d}-var', imaj, True)
        kos(w/f'{d}-yok', imaj, False)
