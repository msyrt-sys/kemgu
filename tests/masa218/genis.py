"""Kırpılmamış tek ve çift başlangıçlı RAM satırları ile gri yazı karışımı."""
from olc import KAYNAK, eklenti, m, oku, Path, TemporaryDirectory, os
from piksel import govde

AD = ('dolgu', 'kopya', 'gri')
TAVAN = {'dolgu': 750000, 'kopya': 1200000, 'gri': 1800000}


def uygun(ad, n):
    return 0 < n <= TAVAN[ad]


YUK = """
işlev kullanici_main(argc: tam64,argv: tam64) -> tam64 {
    değişken p: tam64=kag_ayir(16384);
    eğer p==0 { ver 1; }
    değişken c: Yuzey=yuzey_bagla(p,4096,512,8,512);
    değişken i: tam32=0;
    masa_profil_saat();
    iken i<256 {
        masa_doldur(c,i%8,0,480+i%17,4,i);
        i=i+1;
    }
    masa_profil_saat();
    i=0;
    masa_profil_saat();
    iken i<256 {
        masa_kopyala(c,i%8,4,c,i%8,0,480+i%17,4);
        i=i+1;
    }
    masa_profil_saat();
    değişken v: tam32=yuzey_oku(c,8,4);
    eğer v!=255 { ver 2; }
    i=0;
    masa_profil_saat();
    iken i<65536 {
        v=yazi_gri_renk(v,i*739,(i%15)+1);
        i=i+1;
    }
    masa_profil_saat();
    kag_satir(tam_metin(v olarak tam64));
    ver 0;
}
"""


def olc(w, masa, gri):
    s = next(l for l in masa.splitlines() if l.startswith('kullan drivers::ekran::yuzey::'))+'\n'
    s += ''.join(govde(masa, a) for a in ('term_sayi_koy', 'masa_doldur', 'masa_kopyala'))
    s += govde(gri, 'yazi_gri_renk').replace('genel ', '')
    s += govde(oku(Path('runtime/kullanici/arm64/parcalar/masaustu.kem')), 'masa_profil_saat')
    p = w/'genis.kem'
    p.write_text(s+YUK, encoding='utf-8', newline='')
    elf = w/'masaustu.elf'
    m.derle('build/codegen', p, elf, arm=True)
    ek, say = eklenti(w, AD)
    v = 255
    for i in range(65536):
        k = i%15+1
        v = sum(((((v >> j) & 255)*k + (((i*739) >> j) & 255)*(16-k)+8)//16) << j for j in (0, 8, 16))
    with m.kabuk_ac(w/'arm', Path('build/kem_os.img'), dosyalar={'bin': {'g.elf': elf.read_bytes()}}, ek=ek) as (c, q, _):
        assert len(q.call('query-cpus-fast')) == 1 and not q.call('query-kvm')['enabled']
        c.komut('baslat g', f'{v}\n'.encode())
        c.komut('sonuc', b'0\n')
    for ad, (n, agir) in zip(AD, say(), strict=True):
        print(ad, n, agir)
        assert uygun(ad, n), (ad, n)
        assert not uygun(ad, TAVAN[ad]+1)


if __name__ == '__main__':
    os.environ['KEMGU_HIZLANDIRICI'] = 'tcg'
    with TemporaryDirectory(dir='build', prefix='genis218-') as td:
        olc(Path(td).resolve(), oku(KAYNAK), oku(Path('drivers/ekran/yazi_gri.kem')))
