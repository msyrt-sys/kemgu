"""BSP, boş kontrolüyle WFE arasında ilk işi yayımlar. Diğer iki AP boştadır."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from ag_arm_derle import derle
from arm_smp_kahin import makine
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from surec_elf import derle as kullanici_derle
from qemu_arm import hizlandirici
from smp_kahin import sayac, semboller


def kos(w):
    s = Path('build/kem_os_comb.kem').read_text(encoding='utf-8')

    def ekle(a, b):
        nonlocal s
        assert s.count(a) == 1, a
        s = s.replace(a, b)

    ekle('işlev main() -> tam32 {', 'işlev eski_ana() -> tam32 {')
    s += '\n'+Path('tests/qemu/arm_surec_konuk.kem').read_text(encoding='utf-8')
    ekle('kap_kos(kap_dosya_adr(),4,1)', 'kap_kos(kap_dosya_adr(),1,0)')
    ekle('kg_yaz64(d+KAP_KUYRUK,((1 olarak tam64)<<n)-1);','kg_yaz64(d+KAP_KAYIT+56,2);')
    ekle('    kap_isci(kas_yerel(),d);', '''    iken kas_edin(d+120)==0 veya kas_edin(d+KAP_KUYRUK+2*64+40)==0 veya kas_edin(d+KAP_KUYRUK+3*64+40)==0 { }
    değişken bayrak: tam64=kak_kesmesiz_al(d);
    kap_sinyal_uyandir(d,d+KAP_KAYIT,0);
    kak_kesmesiz_birak(d,bayrak);
    kg_yaz64(d+120,2);
    kap_isci(kas_yerel(),d);''')
    ekle('değişken r: tam64=kap_sec(d,cpu);','''eğer cpu!=0 { kg_yaz64(kendi+24,kg_oku64(kendi+24)+1); }
        değişken r: tam64=kap_sec(d,cpu);''')
    # Önce eski olayları tüket. BSP sıraya yazıp kilidi bırakana kadar
    # AP1 uyku komutuna geçemez. İkinci ve üçüncü AP'nin kuyruğu hep boş.
    ekle('kap_bos_bekle();', '''kg_yaz64(kendi+40,kg_oku64(kendi+40)+1);
            eğer cpu==1 ve kas_edin(d+120)==0 {
                güvensiz { satıriçi_asm { mimari: arm64 şablon: r#"sevl
wfe"# bozulan("~{memory}") } }
                kg_yaz64(d+120,1);
                iken kas_edin(d+120)!=2 { }
            }
            kap_bos_bekle();''')
    kod = w/'olay.kem'
    kod.write_text(s, encoding='utf-8', newline='')
    img = derle(w, Path('build/codegen'), kod, koru=('kap_etkin',))
    asm = subprocess.check_output(['llvm-objdump', '-d', '--no-show-raw-insn',
                                   '--disassemble-symbols=kap_isci', img.with_suffix('.elf')], text=True)
    assert asm.count('wfe') >= 2, 'olay tüketiminden sonra ürün WFE komutu yok'
    sim = semboller(img.with_suffix('.elf'))
    for hiz in (['tcg', 'kvm'] if hizlandirici() == 'kvm' else ['tcg']):
        dene(w, img, sim, hiz)


def dene(w, img, sim, hiz):
    with makine(w, img, Path('build/kem_user.elf'), 4, hiz, 3, netdev=None) as (q, p, seri):
        assert len(q.call('query-cpus-fast')) == 4
        bekle('ARM SUREC SON', seri.read_bytes, lambda b: b'ARM SUREC SON' in b, sure=15, surec=p)
        q.call('stop')
        d = sayac(q, w, sim['kap_etkin'])
        assert d

        def oku(ofs):
            return sayac(q, w, d+ofs)

        # +24 başlangıçta bir, +40 başlangıçta sıfır. +32 bitiş işareti.
        sayilar = [oku(128+i*64+24)-1 for i in range(1, 4)]
        uyku = [oku(128+i*64+40) for i in range(1, 4)]
        print('WFE geçişleri', uyku, 'AP kilit girişleri', sayilar, 'işçi maskesi', oku(4224+32),
              'vekil', oku(4224+128), flush=True)
        assert min(uyku) > 0 and all(oku(128+i*64+32) == 1 for i in range(1, 4))
        assert oku(120) == 2 and oku(80) == 1 and oku(4224+32) == 2
        assert oku(4224+40) == 0 and oku(4224+128) == 2
        assert sayilar[0] > 0 and sayilar[1:] == [0, 0]


def islemci(w):
    kaynak = w/'cpu.kem'
    kaynak.write_bytes(Path('tests/drivers/hiz179/cpu.kem.in').read_bytes())
    elf = w/'cpu.elf'
    kullanici_derle('build/codegen', kaynak, elf, arm=True)
    img = Path('build/kem_os.img').resolve()
    sim = semboller(img.with_suffix('.elf'))
    for n in (4, 1):
        with kabuk_ac(w/str(n), img, dosyalar={'bin': {'cpu.elf': elf.read_bytes()}},
                      ek=('-smp', str(n), '-no-reboot')) as (s, q, _):
            assert len(q.call('query-cpus-fast')) == n
            sonuc = s.komut('baslat cpu')
            print('vCPU', n, 'kas_adet', sayac(q, w, sim['kas_adet']), 'SVC 91/94', sonuc, flush=True)
            assert sonuc == str(n).encode()+b'\n'+n*b'0\n0\n'
            s.komut('sonuc', b'0\n')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build', prefix='w179-') as yer:
        kos(Path(yer).resolve())
    with TemporaryDirectory(dir='build', prefix='cpu179-') as yer:
        islemci(Path(yer).resolve())
