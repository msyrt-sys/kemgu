"""Konuk simgeleri ve Dalga 115 sayaçları aynı tek vCPU'da."""
import struct
import subprocess

from yas115 import Sayac


class Iz(Sayac):
    def __init__(self, w, uygulama):
        k = w/'k.elf'
        super().__init__(w, k, uygulama)
        self.yol_iz = w/'iz.bin'
        self.pc = {}
        for elf, adlar in [(k, '''main ps2_kesme_kur hazir kabuk ke_kabuk_hazir
                kdl_ps2_irq ksv_gop_dikdortgen hiz173_disk hiz173_sec kxs_hazirla kdl_smp_kapi_14 kdl_smp_kapi_128
                kxs_sonuc_al kdl_dilim_gir kxs_smp_gir bd_dogrudan_yaz bd_dogrudan_oku'''),
                (uygulama, 'kullanici_main')]:
            sim = {s.split()[-1]: int(s.split()[0], 16)
                   for s in subprocess.check_output(['nm', elf], text=True).splitlines() if len(s.split()) == 3}
            self.pc.update({sim[ad]: ad for ad in adlar.split()})
        self.pc[struct.unpack_from('<Q', k.read_bytes(), 24)[0]] = 'giris'
        so = w/'iz.so'
        subprocess.run(['cc', '-O2', '-Wall', '-Wextra', '-Werror', '-shared', '-fPIC',
                        'tests/hizos173/iz.c', '-o', so], check=True)
        self.ek += ['-plugin', ','.join([str(so), f'yol={self.yol}', f'iz={self.yol_iz}', *(f'pc={a:x}' for a in self.pc)])]

    def olay(self, bas=0):
        with self.yol_iz.open('rb') as f:
            f.seek(bas)
            return [(self.pc[pc], n) for pc, n in struct.iter_unpack('=QQ', f.read())]
