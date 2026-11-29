"""SMP kuyruk deneyini kullanıcı tarafından seçilen fiziksel tabana bağlar."""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


def kos(arac, *args, cikti=False):
    komut = [shutil.which(arac) or arac, *args]
    return subprocess.run(komut, check=True, stdout=subprocess.PIPE if cikti else None,
                          text=True).stdout


def imaj(dizin, taban, uart, nesneler):
    dizin.mkdir(parents=True, exist_ok=True)
    bayrak = ['-target', 'aarch64-unknown-none', '-ffreestanding', '-nostdlib', '-O2',
              '-Wall', '-Wextra', '-Wpedantic', '-std=c11', '-DKEMGU_BARE_METAL',
              '-Iruntime', '-ffunction-sections', '-fdata-sections', '-c']
    kuyruk = dizin/'kuyruk.o'
    surucu = dizin/'uart.o'
    elf = dizin/'smp_queue.elf'
    kos('clang', *bayrak, 'test/bare_metal/smp_queue_arm.c', '-o', kuyruk)
    kos('clang', *bayrak, f'-DKDL_16550_TABAN={uart:#x}', '-DKDL_16550_KAYMA=2',
        'runtime/kdl_runtime_uart_16550_mmio.c', '-o', surucu)
    kos('ld.lld', '-m', 'aarch64linux', '-T', 'linker/bare-metal-aarch64.ld',
        f'--defsym=__kem_yukleme_tabani={taban:#x}',
        f'--section-start=.user={taban+0x2000000:#x}', '--gc-sections',
        '--defsym=kdl_uart_pl011_putc=kdl_uart_16550_mmio_putc', '-o', elf, kuyruk, surucu, *nesneler)
    # Kuyruk EL1'de çalışır. Yüklenebilir parçalar beklenen pencereye
    # sığmadan düz imaj üretmek seyrek bir adres boşluğunu diske yayabilir.
    baslik = kos('llvm-readelf', '-lW', elf, cikti=True)
    yukler = [satir.split() for satir in baslik.splitlines() if satir.lstrip().startswith('LOAD ')]
    if not yukler or any(int(b[3], 16) < taban or
                         int(b[3], 16) + int(b[5], 16) > taban + 0x2200000 for b in yukler):
        raise ValueError('ELF yüklenebilir bölümleri tabanın 34 MiB penceresi dışında.')
    kos('llvm-objcopy', '--remove-section=.user', '-O', 'binary', elf, dizin/'smp_queue.img')
    return elf


def denetle(elf, taban):
    bilgi = kos('llvm-objdump', '-f', elf, cikti=True)
    giris = int(re.search(r'start address:\s*(0x[0-9a-f]+)', bilgi)[1], 16)
    assert giris == taban, (hex(giris), hex(taban))
    # Bağlayıcı aynı adrese PL011 uyumluluk adını da koyabilir.
    simgeler = kos('llvm-nm', '-S', '--defined-only', elf, cikti=True)
    simge = re.search(r'^([0-9a-f]+)\s+([0-9a-f]+)\s+T kdl_uart_16550_mmio_putc$', simgeler, re.M)
    assert simge, '16550 UART simgesi bulunamadı'
    bas, boy = (int(x, 16) for x in simge.groups())
    assert boy > 0
    kod = kos('llvm-objdump', '-d', '--print-imm-hex', '--no-show-raw-insn',
              f'--start-address={bas:#x}', f'--stop-address={bas+boy:#x}', elf, cikti=True)
    # clang sabiti MOVZ/MOVK veya MOV ile kurabilir. Yükleme ve yazmanın
    # gerçekten başvurduğu adresler son sayısal değere göre çözülür.
    reg = {}
    erisim = []
    for satir in kod.splitlines():
        m = re.search(r'\b(movk|movz|mov)\s+[wx](\d+), #(0x[0-9a-f]+|\d+)(?:, lsl #(0x[0-9a-f]+|\d+))?', satir)
        if m:
            r, sayi, kay = int(m[2]), int(m[3],0), int(m[4] or '0',0)
            reg[r] = (reg.get(r,0) & ~(0xffff<<kay) if m[1]=='movk' else 0) | sayi<<kay
        m = re.search(r'\b(ldr|str|ldur|stur)\s+w\d+, \[x(\d+)(?:, #(-?(?:0x[0-9a-f]+|\d+)))?\]', satir)
        if m:
            erisim.append((m[1],reg[int(m[2])]+int(m[3] or '0',0)))
    assert len(erisim)==2 and erisim[0][0].startswith('ld') and erisim[1][0].startswith('st')
    assert [p for _,p in erisim]==[0x16a00014,0x16a00000], erisim
    kaynak=Path('test/bare_metal/smp_queue_arm.c').read_text()
    kaynak_say=(len(re.findall(r'"dc (?:civac|ivac)',kaynak)), kaynak.count('"dsb sy'))
    assert kaynak_say==(2,4),kaynak_say
    kuyruk = kos('llvm-objdump','-d',elf.parent/'kuyruk.o',cikti=True)
    bakim=len(re.findall(r'\bdc\s+(?:civac|ivac),',kuyruk))
    bariyer=len(re.findall(r'\bdsb\s+sy\b',kuyruk))
    assert bakim>=2 and bariyer>=4, (bakim,bariyer)
    print(f'ELF giriş={giris:#x}, LSR={erisim[0][1]:#x}, THR={erisim[1][1]:#x}, '
          f'kaynak DC/DSB=2/4, nesne DC/DSB={bakim}/{bariyer}, {elf}')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin',type=Path)
    p.add_argument('nesneler',nargs='+')
    p.add_argument('--uart',type=lambda s:int(s,0),default=0x16a00000)
    v=p.parse_args()
    try:
        taban=int(os.environ.get('SPARK_YUKLEME_TABANI',''),0)
        if taban <= 0 or taban + 0x2200000 > 1<<48 or taban%4096:
            raise ValueError()
    except ValueError:
        sys.exit('SPARK_YUKLEME_TABANI ile geçerli, sayfa hizalı fiziksel yükleme adresi verin.')
    denetle(imaj(v.dizin,taban,v.uart,v.nesneler),taban)
