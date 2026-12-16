"""ARM RAMFB PNG, seri yılan oyunu ve dosya izinlerini gerçek konukta ölç."""
from pathlib import Path
import subprocess
from traceback import print_exc
from types import SimpleNamespace

from ag_arm_derle import derle
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from calisma_dizini import calisma_dizini
from dalga12_fat import Fat
from dalga12_imaj import DATA
from dalga12_kahin import wait_for
from dalga31_arm_kullanici_kahin import disk_bolum, kayit, parola_yurut
from dalga31_png_kahin import GEN, YUK, paletli, png, png16
from dalga31_yilan_kahin import ekran as yilan_ekrani
from psf_kahin import screendump


def png_goster(c, q, dizin, komut, bek, gen=GEN, yuk=YUK, cikis=b'q'):
    c.yaz(komut.encode() + b'\n')
    assert c.bekle(b'PNG HAZIR Q cikis\n') == komut.encode() + b'\nPNG HAZIR Q cikis\n'

    def kare():
        g, h, px = screendump(q.f, dizin / 'png.ppm', q.response)
        assert (g, h) == (640, 400)
        return all(
            px[y*3*g:(y+1)*3*g] == (bek[y*3*gen:(y+1)*3*gen] if y < yuk else b'')
            .ljust(3*g, b'\0') for y in range(h)
        )
    wait_for(c.surec, kare, seconds=8)
    c.yaz(cikis)
    assert c.bekle(ISTEM) == ISTEM


def oyun(c, q, dizin, rekor, oyna):
    c.yaz(b'yilan\n')
    assert c.bekle(b'YILAN HAZIR\n') == b'yilan\nYILAN HAZIR\n'
    goruntu = SimpleNamespace(q=q, p=c.surec, w=dizin, output=c.seri.read_bytes)
    yilan_ekrani(goruntu, (7,5), [(6,5),(5,5)], (8,5), 0, rekor=rekor)
    if oyna:
        c.yaz(b'\r\n\x1b[D')
        yilan_ekrani(goruntu, (8,5), [(7,5),(6,5),(5,5)], (9,4), 1, rekor=1)
        c.yaz(b'\x1b[B')
        yilan_ekrani(goruntu, (8,6), [(8,5),(7,5),(6,5)], (9,4), 1, rekor=1)
    c.yaz(b'q' if oyna else b'\x1b')
    assert c.bekle(ISTEM) == ISTEM


def medya_kos(w, imaj):
    goruntu = {
        'goster /ev/GORUNTU/A.PNG': png(4),
        'goster /ev/GORUNTU/P.PNG': paletli(4),
        'goster /ev/GORUNTU/R.PNG': png16(6),
    }
    genis_g, genis_h = 800, 29
    genis, model = png(4, gen=genis_g, yuk=genis_h)
    dar_g, dar_h = 640, genis_h * 640 // genis_g
    bek = b''.join(model[(y*800//640*genis_g+x*800//640)*3:
                         (y*800//640*genis_g+x*800//640)*3+3]
                   for y in range(dar_h) for x in range(dar_g))
    ortam = {ad.rsplit('/',1)[1]: b for ad, (b, _) in goruntu.items()}
    ortam.update({'GENIS.PNG': genis, 'BOZUK.PNG': png(4, bozuk=True)[0]})
    kok = w/'ext'
    kok.mkdir(parents=True)
    (kok/'gizli.png').write_bytes(goruntu['goster /ev/GORUNTU/A.PNG'][0])
    ext = w/'izin.ext2'
    with ext.open('wb') as f:
        f.truncate(64 * 1024**2)
    subprocess.run(['mke2fs','-q','-F','-t','ext2','-d',kok,ext],check=True)
    hesap = (kayit('yon',1001,0,'yonparola') +
             kayit('ada',1000,42,'adaparola').replace(b':/ev:',b':/ev/ADA:') +
             kayit('bora',1002,42,'boraparola').replace(b':/ev:',b':/ev/BORA:'))
    dosyalar = {'sistem': {'kullanicilar': hesap}, 'GORUNTU': ortam, 'ADA': {}, 'BORA': {}}
    dizin = w/'ramfb'
    with kabuk_ac(dizin, imaj, True, dosyalar=dosyalar, bolumler=((ext,0,DATA),)) as (c,q,_):
        c.komut('yilan', b'HATA giris gerekli\n')
        parola_yurut(c,'giris yon','yonparola',b'GIRIS yon\n')
        c.komut('yonetici bagla ext2-rw virtio0p3 /mnt/veri',b'')
        c.komut('yonetici sahiplik 0:0 /mnt/veri/gizli.png',b'')
        c.komut('yonetici kip 600 /mnt/veri/gizli.png',b'')
        c.komut('cikis',b'GIRIS HAZIR\n')
        parola_yurut(c,'giris ada','adaparola',b'GIRIS ada\n')
        c.komut('goster /mnt/veri/gizli.png', b'HATA EACCES: izin reddedildi\n')
        c.komut('goster /ev/GORUNTU/BOZUK.PNG', b'HATA PNG bicimi\n')
        c.komut('yilan fazla', b'HATA yilan arguman almaz\n')
        for komut, (_,model) in goruntu.items():
            png_goster(c,q,dizin,komut,model)
        png_goster(c,q,dizin,'goster /ev/GORUNTU/GENIS.PNG',bek,dar_g,dar_h,b'\x1b')
        oyun(c,q,dizin,0,True)
        oyun(c,q,dizin,1,False)
        c.komut('cikis',b'GIRIS HAZIR\n')
        parola_yurut(c,'giris bora','boraparola',b'GIRIS bora\n')
        oyun(c,q,dizin,0,False)
        q.call('quit')
        assert c.surec.wait(timeout=8)==0
    fat = Fat(disk_bolum(dizin/'disk.img',2))
    assert fat.get('/ADA/.yilan-rekor')==b'1\n'
    for ad in ('/BORA/.yilan-rekor','/.yilan-rekor'):
        try:
            fat.get(ad)
        except KeyError:
            continue
        raise AssertionError(ad)
    with kabuk_ac(w/'aygitsiz',imaj) as (c,_,__):
        c.komut('goster /GORUNTU/A.PNG',b'HATA ramfb yok\n')
        c.komut('yilan',b'HATA ramfb yok\n')
    print('ARM MEDYA OK PNG RGBA/palet/16 bit/ölçek, EACCES ve iki hesabın yılan rekoru',flush=True)


if __name__ == '__main__':
    with calisma_dizini(prefix='d32-arm-medya-') as td:
        hatalar = []
        for ad in ('kemgu','codegen'):
            w = Path(td)/ad
            try:
                imaj = derle(w/'derle',Path('build')/ad,Path('build/kem_os_comb.kem'))
                medya_kos(w,imaj)
                print(f'ARM medya {ad} rc=0',flush=True)
            except Exception as e:
                hatalar.append((ad,repr(e)))
                print(f'ARM medya {ad} rc=1: {e!r}',flush=True)
                print_exc()
        assert not hatalar, hatalar
