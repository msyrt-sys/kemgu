"""Bölge kapanınca serbest listenin aynı blokları kullandığını konukta ölç."""
from pathlib import Path
import re
import sys
from unittest.mock import patch

import ir_calisma
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga55_ir import llvm
from surec_elf import derle
from surec_imaj import imajlar

# Her tur iki ayrı ayırma ve iki farklı işaret. Toplam 4096 * 2 * 24576 bayt.
GOVDE = b'''declare i64 @ir_doluluk()
define i32 @main() noredzone {
entry:
  %0 = call ptr @kdl_global_bolge_al()
  br label %bb0
bb0:
  %1 = phi i32 [ 0, %entry ], [ %10, %bb1 ]
  %2 = call ptr @kdl_bolge_olustur()
  %3 = call ptr @kdl_bolge_ayir(ptr %2, i64 24576)
  %4 = call ptr @kdl_bolge_ayir(ptr %2, i64 24576)
  store i32 40, ptr %3
  store i32 2, ptr %4
  %5 = load i32, ptr %3
  %6 = load i32, ptr %4
  %7 = add i32 %5, %6
  call void @kdl_bolge_serbest(ptr %2)
  %8 = icmp ne i32 %7, 42
  br i1 %8, label %bb3, label %bb1
bb1:
  %9 = call i64 @ir_doluluk()
  %10 = add i32 %1, 1
  %11 = icmp slt i32 %10, 4096
  br i1 %11, label %bb0, label %bb2
bb2:
  call void @kdl_yazdir_tam64(i64 %9)
  ret i32 %7
bb3:
  ret i32 1
}
'''


def kos(w, d):
    elf = w / 'ir.elf'
    with patch.object(ir_calisma, 'GIRISLER', (*ir_calisma.GIRISLER, 'ir_doluluk')):
        derle(d, Path('test/kullanici/parcalar/ir_elf.kem'), elf)
    ir = llvm(Path('test/cg_korpus/cg1_sabit.kem')).split(b'define ')[0] + GOVDE
    dosya = {'uzun.ll': ir, 'tek.ll': ir.replace(b'%10, 4096', b'%10, 1'),
             'ret.ll': ir.replace(b'serbest(ptr %2)', b'serbest(ptr %0)')}
    assert len(set(dosya.values())) == 3
    usb, nvme, sata = imajlar(w, {'ir.elf': elf.read_bytes()}, dosyalar=dosya)
    olcum = []
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = BoruConsole(w, q, p, ser)
        for ad in ('tek', 'uzun', 'ret'):
            def cevir(ham):
                if ad == 'ret':
                    assert b'kdl_bolge_serbest(ptr %0)' in ham and ham.endswith(b'cikis=1]\n'), ham
                else:
                    assert ham.startswith(b'ELF bayt') and ham.endswith(b'cikis=0]\n'), ham

            def olc(ham):
                m = re.fullmatch(fr'(\d+)\n\[{ad}\.elf pid=\d+ cikis=42\]\n'.encode(), ham)
                assert m, (ad, ham)
                olcum.append(int(m[1]))

            c.run(f'calistir /ev/bin/ir.elf /ev/veri/{ad}.ll /ev/{ad}.elf', cevir)
            if ad != 'ret':
                c.run(f'calistir /ev/{ad}.elf', olc)
        c.shutdown()
    fat = Fat(usb[1].read())
    assert 'ret.elf' not in {s.lower() for s in fat.directory(fat.root)}
    assert olcum[0] == olcum[1] and 2 * 65536 <= olcum[0] < 3 * 65536, olcum
    print('DALGA56 BOLGE OK', d, olcum)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
