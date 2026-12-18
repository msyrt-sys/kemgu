"""Aynı konukta yığın ve yazmaç sürümlerini sırayla ölç."""
from pathlib import Path
import re
import shutil
from statistics import median
import sys

from acilis_kaydi import icerik
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from dalga55_ir import llvm
from dalga55_korpus import konak
from surec_elf import derle
from surec_imaj import imajlar

PARCA = Path('test/kullanici/parcalar')
KAYNAK = '''işlev main() -> tam32 {
    değişken x: tam32 = 0;
    iken x < 32000000 {
        x = x+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1;
    }
    yazdir_tam(x);
    ver 42;
}'''


def kos(w, d):
    dosya = w / 'zincir.kem'
    dosya.write_text(KAYNAK, encoding='utf-8')
    ir = llvm(dosya)
    assert ir.count(b'add i32') == 16
    kod, beklenen = konak(w, dosya)
    assert (kod, beklenen) == (42, b'32000000\n')
    # Denetim varyantı yalnız çalışma dizininde kurulur.
    degis = 'sabit IR_YAZMAC: mantıksal=doğru;'
    ilk = (PARCA / 'ir_elf.kem').read_text(encoding='utf-8')
    assert ilk.count(degis) == 1
    eski = w / 'ir_elf.kem'
    eski.write_text(ilk.replace(degis, degis.replace('doğru', 'yanlış')), encoding='utf-8')
    for ad in ('ir_arm64.kem', 'ir_x86_64.kem'):
        shutil.copyfile(PARCA / ad, w / ad)
    olc = (PARCA / 'ir_olc.kem').read_text(encoding='utf-8')
    assert olc.count('/ev/bin/ir.elf') == 1
    (w / 'eski_olc.kem').write_text(olc.replace('/ev/bin/ir.elf', '/ev/bin/eski.elf'), encoding='utf-8')
    program = {}
    for ad, p in [('ir', PARCA / 'ir_elf.kem'), ('eski', eski), ('s', PARCA / 'ir_olc.kem'),
                  ('e', w / 'eski_olc.kem'), ('kemgu', Path('test/kullanici/kemgu.kem'))]:
        elf = w / (ad + '.elf')
        derle(d, p, elf)
        program[elf.name] = elf.read_bytes()
    sira = [a + str(i) for i in range(5) for a in ('es' if i % 2 == 0 else 'se')]
    dosyalar = {ad + '.kem': dosya.read_bytes() for ad in sira}
    usb, nvme, sata = imajlar(w, program, dosyalar=dosyalar)
    sure = {'e': [], 's': []}
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = BoruConsole(w, q, p, ser)
        for ad in sira:
            def sonuc(ham):
                m = re.fullmatch(fr'\d+\n(\d+)\n42\n\[{ad[0]}\.elf pid=\d+ cikis=0\]\n'.encode(), ham)
                assert m and int(m[1]) > 0, (ad, ham)
                sure[ad[0]].append(int(m[1])*10)
            c.run(f'calistir /ev/bin/{ad[0]}.elf {ad}', sonuc)
        c.shutdown()
    fat = Fat(usb[1].read())
    boy = {'e': set(), 's': set()}
    for ad in sira:
        assert icerik(fat, ad + '.ll') == ir
        assert icerik(fat, ad + '.out') == beklenen
        boy[ad[0]].add(len(icerik(fat, ad + '.elf')))
    (eski_boy,), (yeni_boy,) = sorted(boy['e']), sorted(boy['s'])
    assert 0 < yeni_boy < eski_boy, boy
    print('D56 YAZMAC', d, eski_boy, yeni_boy, sure,
          round(100*(1-median(sure['s'])/median(sure['e'])), 2), flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
