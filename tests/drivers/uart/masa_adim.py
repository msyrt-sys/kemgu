"""Aynı dikdörtgen döngüsünü dolgu baytları olan bellekte sına."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess


def dene():
    kaynak = Path('test/ornekler/kem_os_x86_vfs_ortak.kem').read_text(encoding='utf-8')
    bas = kaynak.index('işlev ksv_gop_dikdortgen(')
    son = kaynak.index('\n}', bas)+2
    # GOP satır aktarımı yerine, yazılan her sözcüğün adresini ve kaynağını denetle.
    # Python: [(128+(1+r)*28+4, 512+r*20) for r in range(3)]
    kod = '''
yapı Ekran { fb: tam64; adim: tam64; bicim: tam32; }
küresel değişken say: tam64=0;
işlev ksv_gop_satir(hedef: tam64,kaynak: tam64,n: tam64,bicim: tam32) {
    güvensiz {
        eğer hedef==160+say*28 ve kaynak==512+say*20 ve n==3 ve bicim==1 { say=say+1; }
        değilse { say=100; }
    }
}
''' + kaynak[bas:son] + '''
işlev main() -> tam32 {
    değişken e: Ekran=Ekran {fb:128,adim:28,bicim:1};
    ksv_gop_dikdortgen(e,1,1,3,3,512,5);
    güvensiz { eğer say!=3 { ver 1; } }
    ver 0;
}
'''
    with TemporaryDirectory(dir='build', prefix='adim76-') as tmp:
        p = Path(tmp)/'adim.kem'
        p.write_text(kod, encoding='utf-8')
        subprocess.run(['bash', 'otomasyon/chatgpt/dogrula.sh', p], check=True)
