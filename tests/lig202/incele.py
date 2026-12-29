"""C202 örneklerini iki yerel derleyici girişiyle üret ve ARM64 komutlarını say."""
from pathlib import Path
import re
import subprocess as sp
import tempfile
from olc import lig

ORNEK = """işlev maske(b: Dizi<tam8>) -> mantıksal {
    değişken v: vektör<tam8, 64> = vektor_yukle(b, 0);
    değişken h: vektör<tam8, 64> = vektor_doldur(90);
    değişken m = vektor_esit(v,h);
    ver vektor_veya_azalt(vektor_alt(m) | vektor_ust(m));
}
işlev uc(a: metin, b: metin, c: metin) -> metin {
    ver metin_birlestir(metin_birlestir(a,b),c);
}
işlev sat(h: DosyaTutamacı, d: Dizi<dtam8>) -> tam32 {
    ver dosya_parca_oku(h,d,65536,doğru);
}
işlev bayt(s: metin) -> Dizi<tam8> { ver metin_baytlari(s); }
"""


def incele(d):
    ll = lig.derle(d, 'ornek', ORNEK)
    ir = lig.oku(ll)
    kod = sp.check_output(['build/codegen','--llvm',ll.with_suffix('.kem')],timeout=15)
    if kod != ll.read_bytes():
        raise ValueError('Derleyici çıktıları farklı')
    print(ORNEK)
    for s in ir.splitlines():
        if re.search(r'call .*@kdl_(metin_birlestir|dosya_parca_oku|metin_baytlari)|icmp eq <64|shufflevector <64 x i32>|call i1 @llvm.vector.reduce.or',s):
            print(s[:135])
    asm = sp.check_output(['clang','-target','aarch64-linux-gnu','-O3','-Wno-override-module',
                           '-S',ll,'-o','-'],encoding='utf-8',timeout=15)
    govde = asm.split('\nmaske:')[1].split('.Lfunc_end')[0]
    for op in ('cmeq','ushll','ushll2','umaxv'):
        print(op,len(re.findall(r'^\s*'+op+r'\s',govde,re.M)))


if __name__=='__main__':
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir='build',prefix='incele202-') as td:
        incele(Path(td))
