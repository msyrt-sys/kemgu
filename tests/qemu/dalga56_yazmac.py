"""Aynı konukta yığın, RAX ve kısa sabit sürümlerini dönüşümlü ölç."""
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
    # Aynı kaynak ve çalışma zamanı. RAX denetiminde yalnız kısa sabit kapalı.
    ilk = (PARCA / 'ir_elf.kem').read_text(encoding='utf-8')
    olc = (PARCA / 'ir_olc.kem').read_text(encoding='utf-8')
    assert olc.count('/ev/bin/ir.elf') == 1
    araclar = {'ir': PARCA / 'ir_elf.kem', 's': PARCA / 'ir_olc.kem',
               'kemgu': Path('test/kullanici/kemgu.kem')}
    for ad, kip in [('e', 'IR_YAZMAC'), ('r', 'IR_KISA')]:
        degis = f'sabit {kip}: mantıksal=doğru;'
        assert ilk.count(degis) == 1
        klasor = w / ad
        klasor.mkdir()
        for f in ('ir_arm64.kem', 'ir_x86_64.kem'):
            shutil.copyfile(PARCA / f, klasor / f)
        isim = ad + 'ir'
        araclar[isim] = klasor / 'ir_elf.kem'
        araclar[isim].write_text(ilk.replace(degis, degis.replace('doğru', 'yanlış')), encoding='utf-8')
        araclar[ad] = klasor / 'olc.kem'
        araclar[ad].write_text(olc.replace('/ev/bin/ir.elf', f'/ev/bin/{isim}.elf'), encoding='utf-8')
    program = {}
    for ad, p in araclar.items():
        elf = w / (ad + '.elf')
        derle(d, p, elf)
        program[elf.name] = elf.read_bytes()
    sira = [a + str(i) for i, tur in enumerate(('ers', 'rse', 'ser', 'sre', 'esr')) for a in tur]
    dosyalar = {ad + '.kem': dosya.read_bytes() for ad in sira}
    usb, nvme, sata = imajlar(w, program, dosyalar=dosyalar)
    sure = {a: [] for a in 'ers'}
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
    boy = {a: set() for a in 'ers'}
    for ad in sira:
        assert icerik(fat, ad + '.ll') == ir
        assert icerik(fat, ad + '.out') == beklenen
        boy[ad[0]].add(len(icerik(fat, ad + '.elf')))
    (eski,), (rax,), (yeni,) = (sorted(boy[a]) for a in 'ers')
    assert 0 < yeni < rax < eski, boy
    print('D57 YAZMAC', d, eski, rax, yeni, sure,
          round(100*(1-median(sure['s'])/median(sure['r'])), 2), flush=True)


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
