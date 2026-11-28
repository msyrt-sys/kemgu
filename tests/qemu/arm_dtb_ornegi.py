"""DT hücre/ranges örneğinin GIC düğümünü, koşacağı virt kartından alır."""
from pathlib import Path
import subprocess
import sys

from arm_dtb import dugumler, kok_reg
from calisma_dizini import calisma_dizini

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools'))
from qemu_arm import hizlandirici, komut, qemu_ac


def derle(kaynak, cikti):
    dtc = ['dtc', '-q', '-I', 'dts', '-O', 'dtb']
    if hizlandirici() == 'tcg':
        subprocess.run([*dtc, '-o', cikti, kaynak], check=True)
        return
    with calisma_dizini(prefix='arm-dtb-') as td:
        ornek = Path(td) / 'ornek.dtb'
        kart = Path(td) / 'kart.dtb'
        subprocess.run([*dtc, '-o', ornek, kaynak], check=True)
        agac = dugumler(ornek.read_bytes())
        with qemu_ac(komut(['-display', 'none', '-machine', f'dumpdtb={kart}'])) as qemu:
            qemu.wait(timeout=15)
        qemu = dugumler(kart.read_bytes())
        gic, = [v for v in qemu.values() if b'arm,gic-v3' in v.get('compatible', b'').split(b'\0')]
        # Örneğin kök hücre sayılarını ve alt veriyolunun ranges'ini koru.
        yol, = [k for k, v in agac.items() if k.count('/') == 1 and
                set(v.get('compatible', b'').split(b'\0')) & {b'arm,cortex-a15-gic', b'arm,gic-400'}]
        hucre = bytearray()
        for adres, boy in kok_reg(qemu, gic):
            for deger, oz in ((adres, '#address-cells'), (boy, '#size-cells')):
                n = int.from_bytes(agac['/'][oz], 'big')
                hucre.extend(deger.to_bytes(4*n, 'big'))
        alan = ' '.join(f'{b:02x}' for b in hucre)
        sayi = int.from_bytes(gic.get('#redistributor-regions', b'\x01'), 'big')
        yama = f'\n&{{{yol}}} {{ compatible="arm,gic-v3"; reg=[{alan}]; #redistributor-regions=<{sayi}>; }};\n'
        subprocess.run([*dtc, '-o', cikti, '-'], input=kaynak.read_bytes()+yama.encode(), check=True)


if __name__ == '__main__':
    derle(Path(sys.argv[1]), Path(sys.argv[2]))
