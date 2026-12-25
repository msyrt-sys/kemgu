"""H3/H5 deneyleri. Her değişiklik yalnız geçici birleşik çekirdekte yapılır."""
from pathlib import Path
import re

import gorev_bellek_kahin as gb
from dalga101_fp import kos as fp, tek


def deney(ad, dosya, duzenle, *, sure=90, tik=60000):
    with gb.calisma_dizini(prefix='d101-') as td:
        w = Path(td)
        ortak = (gb.KOK/'tests/qemu/gorev_bellek_konuk.kem').read_text(encoding='utf-8')
        ek = Path(__file__).with_name('dalga101_'+dosya+'.kem').read_text(encoding='utf-8')
        konuk = w/'deney.kem'
        konuk.write_text(ortak.split('// --- METIN ---')[0]+ek, encoding='utf-8')
        imaj = gb.derle(w, ad, konuk=konuk, duzenle=duzenle)
        metin, tani, sn = gb.calistir(w, ad, imaj, sure=sure, tik_ust=tik)
        print(ad, dosya, round(sn, 2), metin.strip(), tani, flush=True)
        return metin, tani


def yigin(ad, sabotaj=False):
    def boya(s):
        if sabotaj:
            s = tek(s, 'kg_oku64(alt) != alt', 'kg_oku64(alt) == 1')
        s = tek(s, '    kg_yaz64(kayit, fn_kapanis', '''
    değişken j: tam64=8;
    iken j<KG_DIL_YIGIN { kg_yaz64(yb+j,yb); j=j+8; }
    kg_yaz64(kayit, fn_kapanis''')
        return tek(s, '    free(kg_oku64(kayit + 48)', '''
    değişken yb: tam64=kg_oku64(kayit+48);
    değişken j: tam64=8;
    iken j<KG_DIL_YIGIN ve kg_oku64(yb+j)==yb { j=j+8; }
    d101_dip=KG_DIL_YIGIN-j;
    free(kg_oku64(kayit + 48)''')
    metin, tani = deney(ad, 'yigin', boya)
    derinlik = re.findall(r'^YIGIN (\d+)$', metin, re.M)
    if len(derinlik) != (3 if sabotaj else 2) or not all(640 < int(x) < 65536 for x in derinlik):
        raise AssertionError('Yığın boyama ölçümü geçersiz')
    if sabotaj:
        assert not tani and metin.endswith('GB SON\n')
    else:
        assert 'çekirdek durdu' in tani and 'PANIK: gorev yigini tasti' in metin


if __name__ == '__main__':
    for mimari in ('arm', 'x86'):
        fp(mimari)
        yigin(mimari)
