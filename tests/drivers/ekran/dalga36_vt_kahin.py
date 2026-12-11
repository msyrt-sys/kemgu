"""Kayıtlı tam ekran baytlarını KEMGU ve yerel tmux ızgaralarında karşılaştır."""

import argparse
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import time

GEN = 32
YUK = 8
BEKLENEN = ['KEMGU görüntüleyici', 'Satır 3 ığı', 'Satır 4 öç', 'Satır 5 İŞ',
            'Satır 6 üş', 'Satır 7 ğ', '', 'SON']


def oynatma_kaynagi(veri, cikti='yazdir_metin'):
    return '''
kullan drivers::ekran::konsol::{ Konsol, konsol_yeni, konsol_satir };
kullan drivers::ekran::vt::{ VtDurumu, vt_yeni, vt_bayt };
işlev main() -> tam32 {
    eşleş konsol_yeni(''' + f'{GEN},{YUK},7,0' + ''') { hata(e)=>{ver 1;} tamam(v)=>{
        değişken k: Konsol=v; değişken d: VtDurumu=vt_yeni(7,0);
        değişken b: Dizi<tam32> = [''' + ','.join(map(str, veri)) + '''];
        için x: b { vt_bayt(&değişken d,&değişken k,x); }
        değişken i: tam32=0;
        iken i<k.satirlar { ''' + cikti + '''(konsol_satir(k,i)); i=i+1; }
        ver 0;
    } }
}
'''


def kemgu(kok, veri, derleyici):
    kaynak = kok / 'vt-oynat.kem'
    kaynak.write_text(oynatma_kaynagi(veri), encoding='utf-8')
    ir = kok / f'{derleyici}.ll'
    ikili = kok / derleyici
    with ir.open('wb') as hedef:
        subprocess.run([f'build/{derleyici}', '--llvm', str(kaynak)], stdout=hedef, check=True)
    subprocess.run(['clang', '-x', 'ir', str(ir), '-x', 'none', 'build/kdl_runtime.o', 'build/kdl_runtime_mmio.o',
                    '-o', str(ikili)], check=True)
    veri = subprocess.check_output([str(ikili)], text=True, encoding='utf-8', timeout=5)
    return [s.rstrip() for s in veri.splitlines()]


def tmux(kok, kayit):
    komut = ['tmux', '-S', str(kok / 'vt.sock'), '-f', '/dev/null']
    # TTY'nin OPOST kipi kayıttaki LF ve CR baytlarına dokunmamalı.
    oynat = 'stty -opost -echo; cat ' + shlex.quote(str(kayit)) + '; read -r bekle'
    env = dict(os.environ, LC_ALL='C.UTF-8')
    subprocess.run([*komut, 'new-session', '-d', '-x', str(GEN), '-y', str(YUK), oynat], env=env, check=True)
    try:
        son = time.monotonic() + 5
        while True:
            metin = subprocess.check_output([*komut, 'capture-pane', '-p'], encoding='utf-8', env=env)
            satirlar = metin.splitlines()
            if 'SON' in satirlar:
                return satirlar
            if time.monotonic() >= son:
                raise AssertionError(metin)
            time.sleep(0.02)
    finally:
        subprocess.run([*komut, 'kill-server'], check=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kayit', type=Path)
    a = p.parse_args()
    with tempfile.TemporaryDirectory(prefix='d36-vt.', dir='build') as yol:
        kok = Path(yol).resolve()
        vt = tmux(kok, a.kayit.resolve())
        assert vt == BEKLENEN, vt
        for derleyici in ('kemgu', 'codegen'):
            konuk = kemgu(kok, a.kayit.read_bytes(), derleyici)
            assert konuk == vt, (derleyici, konuk, vt)
            print(f'VT {derleyici}: tmux ve beklenen {YUK} satırlık ızgara birebir')
