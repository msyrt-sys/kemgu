"""Dalga 186 işlerini ve ayrı dosyaya yazım sonrası okumayı karşılaştır."""
import argparse
from contextlib import nullcontext
import os
from pathlib import Path
import re
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic_ns

from dalga12_kahin import boot, Console
from kabuk100 import seri_komut
import olc
from ortak import veriler
from seri_akis import SeriAkis
from surec_elf import derle
from surec_imaj import imajlar


def programlar(w, arm):
    if arm:
        saat = olc.parca('runtime/kullanici/arm64/parcalar/masaustu.kem', 'masa_profil_saat')
        saat += olc.parca('runtime/mimari/arm64/kem_gic_hw.kem', 'kz_cntfrq')
    else:
        saat = olc.parca('runtime/mimari/x86_64/kem_pci_hw.kem','bm_tsc_oku')
        saat = saat.replace('bm_tsc_oku','masa_profil_saat')
    elf = {}
    for ad in ('bos','es','is'):
        s = (olc.KOK/(ad+'.kem.in')).read_text(encoding='utf-8')
        if ad=='is':
            s = s.replace('        bildir("olustur_sil ",bas);','''        bildir("olustur_sil ",bas);
        değişken toplam: tam64=0;
        i=0;
        iken i<5 {
            eğer i>0 {
                değişken y: tam64=sis_ac("/ev/veri/yaz",1);
                sis_bayt_koy(p,(65+i) olarak tam32);
                eğer y<3 veya sis_yaz(y,p,1)!=1 veya sis_kapat(y)!=0 { ver 41; }
            }
            değişken f: tam64=sis_ac("/ev/veri/k",0);
            eğer f<3 { ver 42; }
            bas=masa_profil_saat();
            değişken r: tam64=sis_oku(f,p,4096);
            değişken son: tam64=masa_profil_saat();
            eğer i>0 { toplam=toplam+son-bas; }
            eğer r!=4096 veya sis_kapat(f)!=0 { ver 43; }
            değişken j: tam64=0;
            iken j<4096 {
                eğer sis_bayt_al(p+j)!=((j&255) olarak tam32) { ver 44; }
                j=j+1;
            }
            i=i+1;
        }
        kag_satir(metin_birlestir("yazarken ",tam_metin(toplam)));''')
            assert s.count('"yazarken "')==1
        if not arm:
            s = s.replace('/ev/','/diskler/usb0p2/').replace('kz_cntfrq()', '1')
        src = w/(ad+'.kem')
        src.write_text(saat+s,encoding='utf-8',newline='')
        hedef = w/(ad+'.elf')
        derle('build/codegen',src,hedef,arm=arm)
        elf[hedef.name] = hedef.read_bytes()
    return elf


def linux(w):
    s = (olc.KOK/'linux.c').read_text(encoding='utf-8')
    i = s.index('    bildir("kalici"')
    j = s.index('\n',i)
    s = s[:j]+'''
    long toplam = 0;
    for (int i = 0; i < 5; i++) {
        if (i) {
            int y = open("veri/yaz", O_WRONLY);
            unsigned char b = 65+i;
            assert(y >= 0 && write(y, &b, 1) == 1 && fsync(y) == 0 && close(y) == 0);
        }
        int f = open("veri/k", O_RDONLY);
        assert(f >= 0);
        bas = simdi();
        ssize_t n = read(f, veri, 4096);
        long son = simdi();
        if (i) toplam += son-bas;
        assert(n == 4096 && close(f) == 0);
        for (int j = 0; j < 4096; j++) assert(veri[j] == (unsigned char)j);
    }
    printf("yazarken %ld\\n", toplam);
'''+s[j:]
    subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror','-Wpedantic',
                    '-x','c','-','-o',w/'linux'], input=s.encode(),check=True)


def pc(w, elf, cpu):
    usb,nvme,sata = imajlar(w,elf,ek_dizinler=veriler())
    ag = ('-netdev','user,id=n0,ipv6=off','-device','e1000,netdev=n0')
    bas = monotonic_ns()
    with boot(w,usb[0],nvme,sata,klavye='ps2',smp=1,seri_stdio=True,ag_aygitlari=ag) as (q,p,seri), seri.open('rb') as f:
        os.sched_setaffinity(q.call('query-cpus-fast')[0]['thread-id'],{cpu})
        c = Console(w,q,p,seri)
        istem = monotonic_ns()-bas
        hz = int.from_bytes(c.mem(c.symbols['bm_cevrim_us'],8),'little')*1000000
        assert hz>0
        print('TSC',hz,flush=True)
        f.seek(0,2)
        uart = SeriAkis(p,f)
        assert seri_komut(uart,'bagla --yazilabilir usb0p2')==b'\nKABUK_HAZIR\n'
        sonuc = {}
        for ad in ('cpu','disk','dizin','ag'):
            if ad=='disk':
                with usb[1].disk.open('rb') as d:
                    os.fsync(d.fileno())
                    os.posix_fadvise(d.fileno(),0,0,os.POSIX_FADV_DONTNEED)
            with olc.sunucu() if ad=='ag' else nullcontext(ad) as arg:
                ham = seri_komut(uart,'calistir /diskler/usb0p2/bin/is.elf '+str(arg))
                print(ad,ham,flush=True)
                assert re.search(rb'\[is.elf pid=\d+ cikis=0\]\nKABUK_HAZIR\n$',ham)
            for k,v in re.findall(r'^(\w+) (\d+)$',ham.decode(),re.M):
                if k!='hz':
                    assert k not in sonuc and int(v)>0
                    sonuc[k]=int(v)*1e9/hz/olc.IS[k]
        assert sonuc.keys()==olc.IS.keys(), sonuc
        sonuc['istem']=istem
        sonuc['kalici']=sonuc['olustur_sil']
        c.expected=c.output()
        c.shutdown()
        return sonuc


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('taban',type=Path)
    p.add_argument('yeni',type=Path)
    p.add_argument('--cpu',type=int,default=min(os.sched_getaffinity(0)))
    p.add_argument('--tekrar',type=int,default=3)
    a = p.parse_args()
    assert a.tekrar>0 and a.cpu in os.sched_getaffinity(0)
    olc.IS['yazarken']=4
    arm = a.taban.is_file()
    gruplar = {'taban':[], 'yeni':[]}
    with TemporaryDirectory(dir='build',prefix='olc197-') as td:
        w = Path(td).resolve()
        elf = programlar(w,arm)
        if arm:
            linux(w)
            gruplar['linux']=[]
        for i in range(a.tekrar):
            for tur in (('taban','yeni') if i%2==0 else ('yeni','taban')):
                imaj = getattr(a,tur).resolve()
                d = w/(tur+str(i))
                print(i, tur, imaj, flush=True)
                if arm:
                    r = olc.konuk(d,elf,veriler(),imaj,False,a.cpu)
                else:
                    # Yalnız ELF ve ESP girdilerini paylaş. Her ölçümün diskleri ayrıdır.
                    d.mkdir()
                    for ad in ('k.elf','esp'):
                        (d/ad).symlink_to(imaj/ad)
                    r = pc(d,elf,a.cpu)
                gruplar[tur].append(r)
                print('ölçüm',tur,r,flush=True)
            if arm:
                d=w/('linux'+str(i))
                d.mkdir()
                gruplar['linux'].append(olc.linux(d,veriler(),a.cpu))
        for grup in gruplar.values():
            for r in grup:
                r['gecis']=r['boru']/2
        print('ns',*gruplar)
        for ad in (*olc.IS,'gecis','kalici','istem'):
            if ad=='istem' and arm:
                print(ad, *(round(median(r[ad] for r in gruplar[k])) for k in ('taban','yeni')))
            else:
                print(ad,*(round(median(r[ad] for r in grup),1) for grup in gruplar.values()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Denetimler açık olmalı')
    main()
