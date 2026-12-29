"""Tek vCPU, sabit icount, sıfırdan FAT ve kullanıcı ELF'leri."""
from statistics import median
from io import BytesIO
import os
from pathlib import Path
import re
import subprocess
import tarfile
from tempfile import TemporaryDirectory

from arm_blok_kahin import host_liste
from arm_fat_kahin import host_fat
from arm_ramfb_kahin import kabuk_ac
from surec_elf import derle, CODEGEN

KOK = Path(__file__).parent
UYG = Path('test/kullanici')
YOLLAR = {'duzenle': 'acilis ac kaydet liste kopya tus renk arsiv bozuk indeks',
          'bul': 'ara katla gecersiz sinir regex kisa onar uzun bos tam', 'daha': 'sayfa', 'grep': 'desen',
          'tarayici': 'css', 'goster': 'glif'}
VERI = (b'a'*29+b'#1\n')*256

def oku(p):
    return Path(p).read_text(encoding='utf-8')

def parca(yol, ad):
    s = oku(yol)
    bas = s.index('çıplak işlev '+ad+'(')
    return s[bas:s.index('\n}',bas)+2]

def programlar(w):
    ortak = '\n'.join((parca('runtime/kullanici/arm64/parcalar/masaustu.kem','masa_profil_saat'),
                       parca('runtime/mimari/arm64/kem_gic_hw.kem','kz_cntfrq'),oku(KOK/'ortak.kem.in')))
    elf = {}
    adres = {}
    for ad in YOLLAR:
        s = '' if ad=='tarayici' else oku(UYG/(ad+'.kem')).replace('işlev kullanici_main(', 'işlev asil(')
        kaynak = w/(ad+'.kem')
        kaynak.write_text('\n'.join((s,oku(KOK/(ad+'.kem.in')),ortak)),encoding='utf-8',newline='')
        hedef = kaynak.with_suffix('.elf')
        derle(CODEGEN,kaynak,hedef,arm=True)
        elf[hedef.name]=hedef.read_bytes()
        nm=subprocess.check_output(['llvm-nm',hedef],text=True)
        adres[ad]=int(re.search(r'^(\w+) b kem_bump$',nm,re.M)[1],16)
    derle(CODEGEN,UYG/'bul.kem',w/'ara.elf',arm=True)
    elf={'ara.elf':(w/'ara.elf').read_bytes(), **elf}
    return elf,adres

def girdi(elf):
    # ELF büyüdüğünde ilk boş küme başka bir FAT sektörüne kaymasın.
    kullanilan = sum((len(b)+511)//512 for b in elf.values())
    assert kullanilan < 640
    elf = {**elf, 'dolgu': bytes((640-kullanilan)*512)}
    b=BytesIO()
    with tarfile.open(fileobj=b,mode='w',format=tarfile.USTAR_FORMAT) as a:
        for i in range(8):
            g=tarfile.TarInfo('dosya'+str(i))
            g.size=512
            a.addfile(g,BytesIO(bytes([65+i])*512))
    return {'liste':{f'f{i:03}':b'' for i in range(1000)},
            'veri':{'t.txt':VERI,'k.txt':b'hedef\n','tr':'İş\nIŞIK'.encode(),'sinir':b'z'*4093+b'\nhedef\n','nul':b'abc\0d', 'a.tar':b.getvalue(),
                    'onar':b'abaaba\xffc', 'uzun':b'a'*4097, 'tam':b'a'*4096}, 'bin':elf}

def istekler(iz):
    # Konuk işaretleri arasındaki gerçek virtio tamamlamaları. ELF yükü dışarıda.
    say=None
    for s in iz.read_text(encoding='utf-8').splitlines():
        if 'pl011_write' in s and s.endswith(' reg DR'):
            c=int(s.split(' value ')[1].split()[0],16)
            if c==ord('~'):
                assert say is None
                say=0
            elif c==ord('!'):
                assert say is not None
                yield say
                say=None
        if 'virtio_blk_req_complete' in s:
            assert s.endswith('status 0'),s
            if say is not None:
                say+=1
    assert say is None

def kos(w,elf,adres):
    iz=w/'iz'
    ek=('-icount','shift=0,sleep=on','-no-reboot','-trace','enable=virtio_blk_req_complete',
        '-trace','enable=pl011_write','-D',str(iz))
    sonuc={}
    with kabuk_ac(w/'q',Path('build/kem_os.img'),dosyalar=girdi(elf),ek=ek,acilista=lambda q:None) as (c,q,_):
        assert not q.call('query-kvm')['enabled'] and len(q.call('query-cpus-fast'))==1
        for ad,yollar in YOLLAR.items():
            for yol in yollar.split():
                ham=c.komut(f'baslat {ad} {yol} {adres[ad]}')
                kod=c.komut('sonuc')
                assert kod==b'0\n',(yol,ham,kod)
                on,son=ham.split(b'!\n')
                beklenen={'acilis':b'1:hedef\n','katla':'2:IŞIK\n'.encode(),
                          'gecersiz':b'HATA metin okuma veya 4096 bayt satir siniri\n',
                          'sinir':b'2:hedef\n', 'regex':b'1:hedef\n',
                          'kisa':b'1:hedef\n', 'onar':b'1:abaaba\xffc\n',
                          'uzun':b'HATA metin okuma veya 4096 bayt satir siniri\n',
                          'bos':b'1:hedef\n', 'tam':b''}
                assert on==b'~\n'+beklenen.get(yol,b''),(yol,on)
                tik,hz,bellek=map(int,son.splitlines())
                assert hz>0 and 1000000000%hz==0
                sonuc[yol]=(tik*(1000000000//hz),bellek)
    disk=w/'q/disk.img'
    fat=host_fat(disk,host_liste(disk)[1][1])
    fat.verify_info()
    for ad in ('t','son','kopya'):
        assert fat.get('VERI/'+ad+'.txt')==VERI,ad
    for (yol,(komut,bellek)),istek in zip(sonuc.items(),istekler(iz),strict=True):
        assert komut>0 and bellek>0
        sonuc[yol]=(komut,istek,bellek)
    return sonuc

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Denetimler kapalı')
    os.environ.update(KEMGU_ARM_HIZ='tcg',KEMGU_ELF_ONBELLEK='0')
    with TemporaryDirectory(dir='build',prefix='u192-') as dizin:
        w=Path(dizin)
        elf,adres=programlar(w)
        olcum=[]
        for tur in range(3):
            d=w/str(tur)
            d.mkdir()
            olcum.append(kos(d,elf,adres))
        for yol in olcum[0]:
            sayilar=[tur[yol] for tur in olcum]
            komut,istek,bellek=map(median,zip(*sayilar))
            print('UY192',yol,komut,istek,bellek, sayilar)
