"""Dalga 196 tabanını 4 MiB boyunca izle. Ölçümler yalnız deney imajında."""
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic_ns, thread_time_ns

from ag_arm_derle import derle
from arm_ramfb_kahin import kabuk_ac
from olcum import AG, program, sunucu, degistir

SAYAC = ('bas', 'son', 'kilit', 'dma', 'cwnd', 'pencere', 'wfi', 'es', 'bildir', 'adet', 'don')


def hazirla(w):
    taban = Path('build/ilk199')
    s = (taban/'kem_os_comb.kem').read_text(encoding='utf-8')
    (w/'tcp.kem').write_bytes((taban/'tcp.kem').read_bytes())
    s = s.replace('kullan drivers::ag::tcp::{', 'kullan build::'+w.name+'::tcp::{')
    s = degistir(s, 'işlev av_elf_tcp(', ''.join(
        f'küresel değişken iz_{k}: tam64=0;\n' for k in SAYAC)+'işlev av_elf_tcp(')

    def ekle(yer, on='', son=''):
        nonlocal s
        s = degistir(s, yer, on+yer+son)

    ekle('değişken kayit: SkKayit=*q;', son='''
        eğer iz_don==18 ve num==78 ve iz_bas==0 { iz_bas=arm_ag_sayac(); }
    ''')
    ekle('        ver n olarak tam64;\n    }\n}\nişlev av_ag_istek(', on='''
        eğer num==79 ve n==1 {
            iz_don=iz_don+1;
            eğer iz_don==19 { iz_son=arm_ag_sayac(); }
        }
    ''')
    ekle('av_tx_kayit==k veya b.tx_boy==AV_TCP_HALKA {', son='''
        eğer iz_bas!=0 ve iz_kilit==0 ve av_tx_kayit==k { iz_kilit=arm_ag_sayac(); }
    ''')
    ekle('av_tx_kayit=0;', son='''
        eğer iz_kilit!=0 { iz_dma=iz_dma+arm_ag_sayac()-iz_kilit; iz_kilit=0; }
    ''')
    ekle('değişken n: tam32=tcp_cikar(&değişken b,v.ag.tx,34,simdi);', son='''
        eğer n==0 ve iz_bas!=0 ve iz_son==0 ve b.tx_boy>b.tx_ucus {
            eğer b.tx_ucus>=b.pencere { iz_pencere=iz_pencere+1; }
            değilse eğer b.tx_ucus>=b.cwnd { iz_cwnd=iz_cwnd+1; }
        }
    ''')
    ekle('        kbk_wfi();\n', '        değişken u199: tam64=arm_ag_sayac();\n',
         '        eğer iz_bas!=0 ve iz_son==0 { iz_wfi=iz_wfi+arm_ag_sayac()-u199; }\n')
    ekle('vblk_y32(base + VM_QUEUE_NOTIFY, 1);', 'değişken es199: tam64=arm_ag_sayac();\n')
    ekle('    vblk_dsb();\n    ver 0;\n}\n\n// Kuyruk boşsa',
         '    eğer iz_bas!=0 ve iz_son==0 { iz_es=iz_es+arm_ag_sayac()-es199; }\n')
    ekle('vblk_y32(v.ag.taban+VM_QUEUE_NOTIFY,1);', 'değişken b199: tam64=arm_ag_sayac();\n',
         'eğer iz_bas!=0 { iz_bildir=iz_bildir+arm_ag_sayac()-b199; iz_adet=iz_adet+1; }')
    yol = w/'iz.kem'
    yol.write_text(s, encoding='utf-8', newline='')
    return derle(w/'iz', Path('build/kemgu'), yol)


class Konak:
    def __init__(self, pid, vcpu):
        self.yollar = [Path(f'/proc/{pid}/task/{i}/schedstat') for i in (pid, vcpu)]

    def oku(self):
        return [monotonic_ns(), thread_time_ns(), *[int(p.read_bytes().split()[0]) for p in self.yollar]]

    def fark(self, ilk):
        return [x-y for x, y in zip(self.oku(), ilk, strict=True)]


def olc(w, imaj, dosyalar):
    simge = subprocess.check_output(['llvm-nm', imaj.with_suffix('.elf')], text=True)
    adres = {l.split()[-1]: int(l.split()[0], 16) for l in simge.splitlines() if len(l.split()) == 3}
    with kabuk_ac(w/'q', imaj, dosyalar=dosyalar, ek=['-no-reboot'], ag=AG) as (c, q, _):
        vcpu, = q.call('query-cpus-fast')
        tid = vcpu['thread-id']
        os.sched_setaffinity(tid, {12})
        with sunucu(True, Konak(c.surec.pid, tid)) as t:
            print(c.komut(f'baslat akis {t.server_address[1]}', sure=40))
            c.komut('sonuc', b'0\n')
        print('konak ns (duvar, sunucu, QEMU ana, vCPU)', t.fark)
        say = {}
        q.call('stop')
        try:
            for k in SAYAC:
                yol = w/'iz.bin'
                yol.unlink(missing_ok=True)
                q.call('pmemsave', {'val': adres['iz_'+k], 'size': 8, 'filename': str(yol)})
                say[k], = struct.unpack('<Q', yol.read_bytes())
        finally:
            q.call('cont')
        print(say, 'toplam', say['son']-say['bas'])
        assert say['don'] == 19 and say['son'] > say['bas'] > 0 and say['adet'] > 0


if __name__ == '__main__':
    os.environ['KEMGU_ARM_HIZ'] = 'kvm'
    with TemporaryDirectory(dir='build', prefix='iz199_') as d:
        w = Path(d).resolve()
        imaj = hazirla(w)
        dosyalar = program(w, True)
        for i in range(3):
            yer = w/str(i)
            yer.mkdir()
            olc(yer, imaj, dosyalar)
