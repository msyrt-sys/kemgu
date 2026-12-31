"""QEMU 8 TCG, tek vCPU. Dalga 207'nin iki saat okuması arasındaki simge sayacı."""
import argparse
import json
import os
from pathlib import Path
import re
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from surum import suruculer

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent/'qemu'))
from bekle import bekle

AYGIT = {
    'nvme': ['-device', 'nvme,drive=d,serial=kem238'],
    'ahci': ['-device', 'ide-hd,drive=d,bus=ide.0'],
    'usb': ['-device', 'qemu-xhci,id=x', '-device', 'usb-storage,bus=x.0,drive=d'],
    'virtio': ['-global', 'virtio-mmio.force-legacy=false', '-device', 'virtio-blk-device,drive=d'],
}
BOY = (4096, 65536, 1048576)
NESNE = [f'build/bm_x86_{ad}.o' for ad in 'start kesme gorev uart yazdir panik'.split()]


def oku(p):
    return Path(p).read_text(encoding='utf-8')


def yaz(p, s):
    p.write_text(s, encoding='utf-8', newline='')


def tek(s, eski, yeni):
    if s.count(eski) != 1:
        raise ValueError((eski, s.count(eski)))
    return s.replace(eski, yeni)


def kaynak(ad):
    # Kapının mevcut PCI ve USB keşfini kullan. Yalnız iş yükü değişir.
    tarif = oku('test/bm_x86_usb_harness.sh')
    rt = re.findall('^RT="(.*)"', tarif, re.M)
    assert len(rt) == 2 and rt[1].startswith('$RT ')
    s = '\n'.join(oku(yol) for yol in rt[1].replace('$RT', rt[0]).split())
    s += '\n'+oku(D/'ortak.kem.in')
    if ad == 'virtio':
        pc = oku('test/ornekler/kem_os_x86.kem')
        saat = pc[pc.index('çıplak işlev microvm_tsc_olc('):pc.index('işlev main()')]
        kur = next(l for l in pc.splitlines() if 'bm_cevrim_us=microvm_tsc_olc();' in l)
        v = tek(oku(D/'virtio.kem.in'), 'işlev main() -> tam32 {', 'işlev main() -> tam32 {\n'+kur)
        return s+saat+v
    k = oku(f'test/ornekler/kem_os_x86_{ad}.kem')
    istek = oku(D/'istek.kem.in')
    if ad == 'usb':
        ilk = k[:k.index('işlev bm_usur(')]
        son = tek(k[k.index('işlev bm_usb_akis('):], 'bm_usb_dosya(', 'akis238(')
        sabit = ('UsbDepo', 'usb_depo', 'mantıksal', 'doğru')
    else:
        ilk = k[:k.index('işlev bm_sur(')]
        son = tek(k[k.index('işlev bm_calis('):], 'bm_akis(', 'akis238(')
        if ad == 'ahci':
            son = tek(son, 'BM_NVME OK', 'BM_AHCI OK')
        sabit = (ad.capitalize()+'Durum', ad, 'metin', '"238"')
    for anahtar, deger in zip(('DURUM', 'SURUCU', 'SONUC', 'BASARI'), sabit):
        istek = istek.replace(anahtar, deger)
    return s+ilk+istek+son


def derle(w, ad, taban, program=None, kur=suruculer):
    kur(w, taban)
    (w/'runtime').symlink_to(Path('runtime').resolve(), target_is_directory=True)
    yaz(w/'k.kem', kaynak(ad) if program is None else program)
    ir = sp.check_output([Path('build/codegen').resolve(), '--llvm', '--mimari',
                          'x86_64-none', 'k.kem'], cwd=w)
    ir = sp.check_output(['awk', '-f', 'test/strip_defined_declares.awk'], input=ir).decode('utf-8')
    # Sadece işareti ayrı simgede tut. Saat okuması başka yollarda da var.
    ir, n = re.subn(r'^(define .*@ayrac238\(.*\) noredzone) \{', r'\1 noinline {', ir, flags=re.M)
    assert n == 1, [l for l in ir.splitlines() if 'ayrac238' in l][:4]
    if ad == 'virtio':
        ir = tek(ir, '@dma_soluklan() noredzone {', '@dma_soluklan() noredzone noinline {')
    yaz(w/'k.ll', ir)
    sp.run(['clang', '-target', 'x86_64-unknown-none', '-ffreestanding', '-nostdlib',
            '-mgeneral-regs-only', '-O2', '-Wno-override-module', '-x', 'ir', w/'k.ll',
            '-c', '-o', w/'k.o'], check=True)
    sp.run(['ld.lld', '-m', 'elf_x86_64', '-T', 'linker/bare-metal-x86_64.ld',
            '-o', w/'k.elf', w/'k.o', *NESNE], check=True)
    if ad == 'virtio':
        asm = sp.check_output(['llvm-objdump', '-d', '--disassemble-symbols=dma_soluklan',
                               '--no-show-raw-insn', w/'k.elf'], text=True)
        assert re.findall(r'^\s*[0-9a-f]+:\s+(\w+)', asm, re.M)[:2] == ['pause', 'retq'], asm
    tablo = {0: 'diger'}
    for satir in sp.check_output(['llvm-nm', '-nS', w/'k.elf'], text=True).splitlines():
        if len(satir.split()) < 4:
            continue
        a, boy, tur, ad = satir.split(maxsplit=3)
        if tur in 'Tt' and int(boy, 16):
            tablo[int(a, 16)] = ad
            if ad == 'ayrac238':
                ilk = int(a, 16)
                son = ilk+int(boy, 16)
    return dict(sorted(tablo.items())), (ilk, son)


def sayac(w, tablo, aralik):
    s = oku('tests/cekirdek207/say207.c')
    if aralik:
        ilk, son = aralik
        s = tek(s, 'pc < 0x54200000 || pc >= 0x54600000', f'pc < {ilk} || pc >= {son}')
    yaz(w/'say.c', s)
    sp.run(['cc', '-O2', '-Wall', '-Werror', '-fPIC', '-shared', w/'say.c', '-o', w/'say.so'], check=True)


def sifirla(w, tablo, adet=6):
    d = [0, len(tablo), adet, *tablo, *([0]*adet*len(tablo))]
    (w/'say').write_bytes(struct.pack(f'={len(d)}Q', *d))


def oku_sayac(w, tablo, beklenen=6):
    d = (w/'say').read_bytes()
    n, boy, adet, *v = struct.unpack(f'={len(d)//8}Q', d)
    assert n == 2*beklenen and adet == beklenen and v[:boy] == list(tablo), (n, boy, adet)
    return [{k: x for k, x in zip(tablo.values(), v[i*boy:(i+1)*boy]) if x}
            for i in range(1, adet+1)]


def komut(w, ad):
    return ['qemu-system-x86_64', '-M', 'microvm' if ad == 'virtio' else 'q35',
            '-accel', 'tcg', '-cpu', 'qemu64', '-m', '256M', '-smp', '1', '-nic', 'none',
            '-display', 'none', '-no-reboot', '-monitor', 'none', '-serial', 'stdio',
            '-drive', f'file={w}/disk.img,format=raw,if=none,id=d', *AYGIT[ad],
            '-plugin', f'{w}/say.so,yol={w}/say']


def imajlar():
    n = BOY[-1]
    b = bytearray(n*4)
    b[:n] = bytes((i*13+i//512+5)&255 for i in range(131072))*8
    once = bytes(b)
    # Üç yazmanın tamamı son imajda ayrı ayrı görülebilmeli.
    for boy in BOY:
        bas = n+boy
        b[bas:bas+boy] = bytes((i*7+i//512+11+boy//4096)&255 for i in range(boy))
    return once, bytes(b)


def calistir(w, argv, imaj, son, linux=False):
    (w/'disk.img').write_bytes(imaj)
    seri = w/'seri'
    # TCG eklentisi için dıştaki QEMU sarmalayıcısında da aynı kipi seç.
    ortam = dict(os.environ, KEMGU_HIZLANDIRICI='tcg')
    with seri.open('wb') as f, sp.Popen(argv, stdout=f, stdin=sp.DEVNULL, env=ortam) as p:
        try:
            b = bekle('aygit238', seri.read_bytes,
                      lambda b: son in b or b'HATA' in b or b'Kernel panic' in b,
                      sure=90 if linux else 15, surec=p, bildirim=seri)
            assert son in b and b'HATA' not in b, b[-800:]
        finally:
            p.terminate()
            try:
                p.wait(timeout=5)
            except sp.TimeoutExpired:
                p.kill()
                p.wait()
                raise
    return b


def dene(w, ad, tablo, imaj, beklenen):
    sifirla(w, tablo)
    b = calistir(w, komut(w, ad)+['-kernel', w/'k.elf'], imaj,
                 ('VIRTIO OK' if ad == 'virtio' else 'BM_'+ad.upper()+' OK').encode())
    assert (w/'disk.img').read_bytes() == beklenen, ('imaj', ad)
    io = re.findall(rb'SAY238\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)', b)
    assert len(io) == 6, b
    sonuc = []
    for i, (s, say) in enumerate(zip(oku_sayac(w, tablo), io)):
        o, y, tur, us = map(int, say)
        bek = s.get('bm_gc_olay_bekle', 0)
        if ad == 'virtio':
            # Ayrı tutulan PAUSE ve RET, her tur tam iki komut.
            tur, kalan = divmod(s.get('dma_soluklan', 0), 2)
            assert not kalan
            bek = s['vblk_gonder']+2*tur
        sonuc.append(dict(ad=ad, boy=BOY[i//2], yon='OY'[i%2], ham=sum(s.values()),
                          islem=sum(s.values())-bek, oku=o, yaz=y, tur=tur, us=us, simge=s))
    return sonuc


def olc(ad, tekrar=1, taban=False):
    with TemporaryDirectory(dir='build', prefix='a238-') as td:
        w = Path(td)
        tablo, aralik = derle(w, ad, taban)
        sayac(w, tablo, aralik)
        once, sonra = imajlar()
        for _ in range(tekrar):
            yield dene(w, ad, tablo, once, sonra)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('ad', nargs='*')
    p.add_argument('-n', type=int, default=1)
    p.add_argument('--taban', action='store_true')
    a = p.parse_args()
    for ad in a.ad or AYGIT:
        for tur in olc(ad, a.n, a.taban):
            print(json.dumps(tur), flush=True)
