"""Aynı tam ekran kaydını ARM64 bare-metal konsolunda karşılaştır."""

import argparse
from pathlib import Path
import subprocess
import sys

from dalga36_vt_kahin import BEKLENEN, oynatma_kaynagi

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kripto'))
from dalga36_kripto_kahin import arm_komutu


CIKTI_KODU = '''
çıplak işlev vt_arm_satir(s: metin) {
    değişken p: metin=metin_birlestir("VT> ",s);
    değişken i: tam32=0;
    iken i<metin_uzunluk(p) { kem_uart_bayt((metin_bayt(p,i) olarak tam32)&255); i=i+1; }
    kem_uart_bayt(10);
}
'''


def kos(w, derleyici, sabotaj):
    w.mkdir(parents=True, exist_ok=True)
    kayit = Path(__file__).with_name('dalga36_tam_ekran.ans').read_bytes()
    s = oynatma_kaynagi(kayit, 'vt_arm_satir')
    if sabotaj:
        asil = Path('drivers/ekran/vt.kem').read_text(encoding='utf-8')
        satir = 'konsol_kaydir_bolge(k,d.ust,alt);'
        assert asil.count(satir) == 1
        kopya = Path(f'build/dalga36/vt_arm_sabotaj_{Path(derleyici).name}.kem')
        kopya.write_text(asil.replace(satir, 'konsol_kaydir_bolge(k,0,k.satirlar-1);'), encoding='utf-8')
        s = s.replace('drivers::ekran::vt', f'build::dalga36::{kopya.stem}')
    kaynak = w / 'vt-arm.kem'
    kaynak.write_text(s.replace('işlev main()', 'işlev vt_arm_oynat()') + CIKTI_KODU + '''
 işlev main() -> tam32 {
    değişken r: tam32=vt_arm_oynat();
    eğer r==0 { vt_arm_satir("TAMAMLANDI"); }
    kem_qemu_cik(r); ver r;
 }
 ''', encoding='utf-8')
    komut = arm_komutu(w, derleyici, kaynak)
    with (w / 'seri.log').open('wb') as f:
        subprocess.run([*komut, '-display', 'none', '-monitor', 'none', '-serial', 'stdio', '-nic', 'none'],
                       stdout=f, stderr=subprocess.STDOUT, timeout=45, check=True)
    satirlar = [l[4:].rstrip() for l in (w / 'seri.log').read_text(encoding='utf-8').splitlines() if l.startswith('VT> ')]
    assert satirlar == [*BEKLENEN, 'TAMAMLANDI'], satirlar
    print(f'{derleyici} ARM64 VT ızgarası {len(BEKLENEN)} satır birebir', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dizin', type=Path)
    p.add_argument('derleyici')
    p.add_argument('--sabotaj', action='store_true')
    a = p.parse_args()
    kos(a.dizin.resolve(), a.derleyici, a.sabotaj)
