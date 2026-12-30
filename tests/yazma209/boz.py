"""Dört bağımsız üretim kopyasını derle. Yalnız beklenen denetimin reddini say."""
from pathlib import Path
from tempfile import TemporaryDirectory
from ag_arm_derle import derle
from kapi import dene


def boz():
    sec = 's.asama==asama ve değil av_fat_ayni(k,p,s,eski)'
    yield 'boşaltma', 'yazildi ve vblk_flush(base)!=0', 'yazildi ve asama!=1 ve vblk_flush(base)!=0'
    yield 'sıra', sec, ('((asama<2 ve s.asama==1-asama) veya (asama>=2 ve s.asama==asama))'
                        ' ve değil av_fat_ayni(k,p,s,eski)')
    # Yeni ipucu yerine dolu kök kümesini iki FSInfo kopyasına da koy.
    yer = 'eşleş av_fat_islem(d,k,p,f.kayitlar) {'
    yield 'ipucu', yer, '''için u: p {
        eğer u.asama==3 ve u.lba<(k.bpb.ayrilmis olarak tam64) {
            av_bayt::yaz_u8(u.veri,492,2); av_bayt::yaz_u8(u.veri,493,0);
            av_bayt::yaz_u8(u.veri,494,0); av_bayt::yaz_u8(u.veri,495,0);
        }
    }
    '''+yer
    yield 'ikinci FAT', sec, sec+' ve (asama!=1 veya s.lba<(k.bpb.ayrilmis olarak tam64)+k.bpb.fat_sektor)'


def kos():
    kaynak = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')
    for ad,eski,yeni in boz():
        with TemporaryDirectory(dir='build',prefix='boz209-') as td:
            w = Path(td).resolve()
            assert kaynak.count(eski)==1 and eski!=yeni
            p = w/'deney.kem'
            p.write_text(kaynak.replace(eski,yeni),encoding='utf-8',newline='')
            imaj = derle(w/'arm',Path('build/codegen'),p)
            try:
                dene(w/'iz',imaj,1)
            except AssertionError as e:
                neden, = e.args
                assert (neden[0] if isinstance(neden,tuple) else neden)==ad, (ad,neden)
                print('BOZ209 RED',ad,neden,flush=True)
            else:
                raise AssertionError(('sessiz bozma',ad))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    kos()
