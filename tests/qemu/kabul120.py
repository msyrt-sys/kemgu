"""Kabul çekirdeği ve yalıtılmış OVMF provası."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from ipaddress import IPv4Address
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from kosucu.masa120 import karar
from sabotaj120 import dene

from dalga76 import gpt, DATA, ESP, oku, pxe, gop_kipi, oturum, uret, elf
from pxe107 import yazma
from yuk.pxe107 import desen


def olaylar():
    def tus(k, mod=0, u=0, bas=2):
        return f'tus {k} {u} {bas} {mod}'

    def yaz(s):
        for c in s:
            yield tus(30, u=ord(c))

    def menu(n):
        yield tus(59, 4)
        for _ in range(n):
            yield tus(336)
        yield tus(28)

    kapat = tus(62, 4)
    yield 'ilk', 104, 72, 10
    yield from menu(0)
    yield 'ac', 120, 104, 10
    yield from yaz('echo ışık')
    yield tus(28)
    yield 'terminal', 120, 176, 4
    yield tus(15, 4)
    yield 'odak', 104, 72, 10
    yield tus(15, 4)
    for x, y, bas in [(148, 106, 0), (148, 106, 1), (252, 154, 1), (252, 154, 0), (0, 0, 0)]:
        yield f'fare {x} {y} {bas}'
    yield 'tasi', '136+(e.gen/1024)*88', '112+(e.gen/1024)*40', 10
    yield tus(347, bas=1)
    yield tus(333)
    yield tus(347, bas=0)
    yield 'dose', 'e.gen/2+8', 8, 10
    yield kapat
    yield 'kapat', 104, 72, 10
    yield from menu(1)
    yield 'dosyalar', 120, 104, 8
    yield tus(336)
    yield 'sec', 280, 176, 4
    yield tus(28)
    yield tus(336)
    yield 'resim', 280, 176, 8
    yield tus(28)
    yield 'goruntule', 136, '72+(e.gen/1024)*64', 13
    yield 'png', 136, '128+(e.gen/1024)*64', 82
    yield kapat
    yield 'geri', 120, 104, 8
    yield kapat
    yield from menu(1)
    yield 'duzenle', 120, 104, 7
    yield from yaz('çığ')
    yield 'turkce', 176, 160, 3
    yield kapat
    # Onayda fiziksel E tarama kodunu da ilet. 30, A tuşudur.
    yield tus(18, u=ord('e'))
    yield from menu(2)
    yield 'ayarlar', 120, 104, 7
    yield tus(59)
    yield 'ag', 120, 160, 12
    yield tus(59)
    yield kapat
    yield from menu(2)
    yield 'gorev', 120, 104, 16
    yield 'liste', 120, 192, 24
    yield tus(60)
    yield 'bellek', 448, 352, 15
    yield kapat
    yield 'don', 104, 72, 10
    # Menü seçimini bir sonraki tur için ilk satıra döndür.
    yield tus(59, 4)
    for _ in range(6):
        yield tus(328)
    yield tus(1)


def bellek_bekle():
    yol = Path('/proc/meminfo')
    if yol.exists():
        while int(yol.read_text().split('MemAvailable:')[1].split()[0]) < 10*1024*1024:
            sleep(10)


def kur(w, cikti, sunucu, dakika):
    bellek_bekle()
    kaynak = Path('test/ornekler/kem_os_x86_kabuk.kem')
    kod = kaynak.read_text(encoding='utf8')
    yer = '        kd_dayanim_yokla();'
    assert kod.count(yer) == 1
    kod = kod.replace(yer, yer+'\n        m120_adim_at(&değişken p,masa_yuva,ke.e);')
    satirlar = []
    for i, olay in enumerate(olaylar()):
        if isinstance(olay, str):
            islem = f'komut="{olay}";'
        else:
            ad, x, y, n = olay
            islem = f'm120_olc(e,"{ad}",{x},{y},{8*n});'
        satirlar.append(f'            {i}=>{{{islem}}}')
    ek = Path('tests/qemu/masa120.kem.in').read_text(encoding='utf8')
    ek = ek.replace('@OLAYLAR@', '\n'.join(satirlar)).replace('@SURE@', str(dakika*60000))
    if not dakika:
        matris = Path('tests/qemu/gop120.kem.in').read_text(encoding='utf8')
        ek = ek.replace('m120_yaz("MASAUSTU HAZIR",boy);',
                        'm120_yaz("MASAUSTU HAZIR",boy); m120_matris(e);')+matris
    # Ürün ağacına yazmadan, aynı UEFI derleme yolunda yalnız kabul
    # kopyasını kullan. Aygıt sayacından hemen sonra, DMA öncesi reddet.
    harness = Path('test/bm_x86_uefi_harness.sh')
    ortak, = [s.split('RT="$RT ')[1].split('"')[0] for s in
              harness.read_text(encoding='utf8').splitlines()
              if s.strip().startswith('kem_os_x86_kabuk.kem)')]
    assert sum(yol.endswith('blok_ortak.kem') for yol in ortak.split()) == 1
    parcalar = []
    for yol in ortak.split():
        metin = Path(yol).read_text(encoding='utf8')
        if yol.endswith('blok_ortak.kem'):
            for ad in ('bd_ic_yazma', 'bd_usb_yazma'):
                say = f'{ad}={ad}+1;'
                assert metin.count(say) == 1
                metin = metin.replace(say, say+' ver hata("kabul salt okunur");')
        if yol.endswith('x86_vfs_ortak.kem'):
            # Gürültüyü azalt, kuyruk ve tüketim onayları bellekte kalır.
            for s in ('MASA ISLENDI', 'MASA KUYRUK'):
                metin = metin.replace(f'bm_yaz("{s}");', '')
        parcalar.append(metin)
    k = w/'kabul120.kem'
    k.write_text('\n'.join([*parcalar, kod, ek]), encoding='utf8')
    rd = w/'rd'
    (rd/'BIN').mkdir(parents=True)
    (rd/'BIN/RENK.PNG').write_bytes(desen())
    (rd/'KEMGU').mkdir()
    (rd/'KEMGU/MASA.CFG').write_bytes(b'ac\n')
    with ThreadPoolExecutor(1) as havuz:
        islem = havuz.submit(elf, 'build/codegen', Path('test/kullanici/masaustu.kem'), rd/'KEMGU/MASAUSTU.ELF')
        subprocess.run(['bash', harness], check=True, env=dict(
            os.environ, KEMGU_TAHLIYE='1', UEFI_YALNIZ_DERLE='1', UEFI_CALISMA_DIZINI=str(w),
            UEFI_DERLEYICI='build/codegen', UEFI_KAYNAK=str(k)))
        islem.result()
    anahtar = w/'test.key'
    anahtar.write_bytes(os.urandom(32))
    uret(w/'k.elf', cikti, anahtar, 3, sunucu, 'codegen', ramdisk=rd)


def prova(w, agac, cpu, kip, dakika):
    bellek_bekle()
    d = w/str(cpu)
    d.mkdir()
    (d/'bos').mkdir()
    fat = d/'bos.fat'
    fat.write_bytes(oku(d/'bos'))
    gpt(d/'usb.img', [(fat, 0, ESP)])
    gpt(d/'nvme.img', [(fat, 0, DATA)])
    cmd = pxe(d, agac)+['-no-reboot', '-smp', str(cpu),
        '-drive', f'if=none,file={d}/nvme.img,format=raw,id=n',
        '-device', 'nvme,drive=n,serial=K120',
        '-drive', f'if=none,file={d}/usb.img,format=raw,id=u',
        '-device', 'usb-storage,bus=x.0,drive=u,bootindex=2']
    cmd[cmd.index('q35')] = 'q35,i8042=off'
    cmd[cmd.index('-device')+1] = 'e1000e,netdev=lan,bootindex=1'
    cmd[cmd.index('-vga')+1] = 'std'
    gop_kipi(d/'vars.fd', kip)
    with oturum(d, cmd, True) as (q, s):
        assert len(q.call('query-cpus-fast')) == cpu
        q.call('cont')
        # Uzun oturumda seri okuyucunun tek işaret için tampon sınırını aşma.
        son = monotonic()+150+dakika*75
        v = bytearray()
        while True:
            v.extend(s.bekle(b'M120 ', sure=min(150, son-monotonic())))
            satir = s.bekle(b'\n', sure=10)
            v.extend(satir)
            if b' HATA ' in satir or b' SON ' in satir:
                break
        v = bytes(v)
        assert b'KEMGU EFI AG IMZA OK' in v and b'RAMDISK kok /ev salt okunur' in v
        assert all(b'DISK '+ad in v for ad in (b'RAM', b'usb0', b'nvme0'))
        assert f'MASAUSTU HAZIR {kip[0]}x{kip[1]}'.encode() in v, v[-220:]
        yazma(q)
        rc, sonuc = karar(v, dakika, matris=not dakika)
        print(cpu, 'vCPU', sonuc)
        assert rc == 0, (rc, sonuc, v[-220:])
        return v


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dakika', type=int, choices=[0, 10, 480], default=0)
    p.add_argument('--imaj', type=Path)
    p.add_argument('--sunucu', default='10.0.2.2')
    a = p.parse_args()
    if a.sunucu:
        IPv4Address(a.sunucu)
    bas = monotonic()
    if a.imaj and (not a.imaj.resolve().is_relative_to(Path('build').resolve()) or not a.sunucu):
        p.error('Yeni build/ alt dizini ve IPv4 sunucu adresi gerekli')
    with TemporaryDirectory(dir='build', prefix='m120-') as td:
        w = Path(td).resolve()
        agac = a.imaj or w/'pxe'
        agac.mkdir()
        kur(w, agac, a.sunucu, a.dakika)
        if not a.imaj:
            if not a.dakika:
                dene(prova(w, agac, 1, (800, 600), 0))
            prova(w, agac, 6, (1024, 768), a.dakika)
    print('M120 OK', round(monotonic()-bas, 2), 'sn')
