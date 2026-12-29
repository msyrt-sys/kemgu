"""İki hedefte aynı kuralı tek başına boz ve tam hata kodunu ara."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import boz
from qemu_arm import kos

D = Path(__file__).parent


def arm(w, s, kod):
    k = w/'deney.kem'
    k.write_text(s, encoding='utf-8', newline='')
    ir = subprocess.check_output(['build/kemgu', '--llvm', '--mimari', 'arm64', k])
    cc = ['clang','-target','aarch64-unknown-none','-ffreestanding','-mgeneral-regs-only']
    subprocess.run(cc+['-O2','-Wno-override-module','-c','-x','ir','-','-o',w/'test.o'], input=ir, check=True)
    subprocess.run(['ld.lld','-Ttext=0x40080000','-o',w/'ram.elf',w/'giris.o',w/'test.o'], check=True)
    seri = w/f'seri{kod}'
    seri.unlink(missing_ok=True)
    kos(['-kernel',str(w/'ram.elf'),'-m','64','-display','none','-nic','none','-no-reboot'],
        seri,str(kod),5,hiz='tcg')
    assert seri.read_bytes()==f'{kod}\n'.encode()


def deney(h, giris):
    def say(ad):
        return int.from_bytes(ad.encode(), 'little')
    # Aynı basamakta aynı karma yuvasına düşmeyen adlar.
    s = f'''
çıplak işlev {giris}() -> tam64 {{
    değişken h: tam64={h};
    değişken p: tam64=h+1500000;
    eğer değil do_kur(h,320) {{ ver 9; }}
    do_dogrula(h,2,10,7,9,1,2);
    do_koy(p,{say('/d/a')});
    değişken a: tam64=do_ad(h,3,p,4,doğru);
    do_koy(p,{say('/d/A')});
    değişken b: tam64=do_ad(h,3,p,4,doğru);
    değişken c: tam64=do_ad(h,3,p,2,doğru);
    do_koy(p,{say('/d/k')});
    değişken k: tam64=do_ad(h,3,p,4,doğru);
    do_fat_koy(h,40,p,1);
    do_koy(p,{say('/d/a')});
    do_yazildi(h,3,p,4,3,10,12,7,9);
    eğer do_al(a)!=0 veya do_al(b)!=0 {{ ver 1; }}
    eğer do_al(c)!=0 {{ ver 2; }}
    eğer do_al(k)==0 veya do_al(h+24)!=12 veya do_al(h+16)!=3 {{ ver 3; }}
    eğer do_fat_al(h,40)!=0 {{ ver 4; }}
    do_iptal(h);
    eğer do_al(k)!=0 {{ ver 7; }}
'''
    for args in ('5,12,13,7,9','4,11,13,7,9','4,12,12,7,9','4,12,13,8,9','4,12,13,7,8'):
        s += f'''
    do_dogrula(h,3,12,7,9,1,2);
    a=do_ad(h,3,p,4,doğru);
    do_yazildi(h,3,p,2,{args});
    eğer do_al(a)!=0 {{ ver 5; }}
'''
    for args in ('4,12,7,9,1,2','3,13,7,9,1,2','3,12,8,9,1,2','3,12,7,8,1,2',
                 '3,12,7,9,2,2','3,12,7,9,1,3'):
        s += f'''
    do_dogrula(h,3,12,7,9,1,2);
    a=do_ad(h,3,p,4,doğru);
    do_dogrula(h,{args});
    eğer do_al(a)!=0 {{ ver 6; }}
'''
    return s+'''
    ver 0;
}
'''


def dene(w):
    boz.hazirla(w)
    subprocess.run(['clang','-target','aarch64-unknown-none','-c',boz.D/'ram.S','-o',w/'giris.o'],check=True)
    s = boz.oku(Path('runtime/kem_dosya_onbellek.kem'))
    once, isaret, sonra = s.partition('işlev do_yazildi(')
    assert isaret
    kurallar = [('do_olasi(a,yol,n)','yanlış',1),('do_olasi(a,yol,ust)','yanlış',2),
                ('do_olasi(a,yol,n)','doğru',3),('do_fat_unut(h);','',4)]
    for kosul in ('do_al(h+16)+1!=surum','do_al(h+24)!=once','sonra<=once',
                  'do_al(h+32)!=aygit','do_al(h+40)!=nesil'):
        kurallar.append((kosul,'yanlış',5))
    for i, ad in enumerate(('bag','yazim','aygit','nesil','uid','gid')):
        kurallar.append((f'do_al(h+{16+i*8})!={ad}','yanlış',6))
    kurallar.append(('eğer h!=0 { do_unut(h); }','',7))
    for ara, yaz, kod in [('', '', 0), *kurallar]:
        t = s
        if kod:
            parca = once if kod>=6 else sonra
            assert parca.count(ara)==1, ara
            yeni = parca.replace(ara,yaz)
            t = yeni+isaret+sonra if kod>=6 else once+isaret+yeni
        boz.kos(w, t, kod, deney(0x100000,'dene193'))
        arm(w, t+'\n'+deney(0x40100000,'ram193'), kod)
        print('KIRMIZI' if kod else 'SAĞLAM', 'ARM64+x86_64', ara, kod, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    with TemporaryDirectory(dir='build',prefix='boz197-') as td:
        dene(Path(td))
