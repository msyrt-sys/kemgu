"""Tek vCPU'da geçici ARM imajına aşama saatleri ekle. Üretim imajına yazmaz."""
from pathlib import Path
import os
from statistics import median
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

from arm_ramfb_kahin import kabuk_ac
from kapali import simge
from olc import programlar
from smp_kahin import sayac


def isaretle(s):
    def ekle(ad, nerede, ne):
        nonlocal s
        i = s.index('işlev '+ad+'(')
        i = s.index(nerede, i, s.index('\n}', i))
        s = s[:i]+ne+'\n'+s[i:]

    s += '\n'+''.join(f'küresel değişken iz197_{i}: tam64=0;\n' for i in range(7))
    s += '''çıplak işlev iz197_sifirla() {
    iz197_6=kz_cntfrq(); iz197_3=0; iz197_1=0; iz197_0=kgic_sayac();
}
'''
    ekle('ael_ac', 'eşleş', 'iz197_sifirla();')
    ad = 'afd_elf' if 'işlev afd_elf(' in s else 'kv_tum_izinle'
    ekle(ad, 'eğer g.dizin_mi', 'güvensiz { iz197_1=kgic_sayac(); }')
    if 'cikti=bayt_sifir(boy olarak tam32)' in s[s.index('işlev '+ad+'('):].split('\n}',1)[0]:
        ekle(ad, 'cikti=bayt_sifir(boy olarak tam32)', 'güvensiz { iz197_1=kgic_sayac(); }')
    parcali = 'işlev ael_parca(' in s
    ekle('ael_ac', 'değişken r: tam64=ael_yeni' if parcali else 'eşleş elf64_coz', 'güvensiz { iz197_2=kgic_sayac(); }')
    yukle = 'ael_parca' if parcali else 'ael_yukle'
    ekle(yukle, 'eğer pa==0', 'değişken zaman197: tam64=kgic_sayac();')
    ekle(yukle, 'eğer s.bayraklar==5', 'güvensiz { iz197_3=iz197_3+kgic_sayac()-zaman197; }')
    ekle('ael_ac', 'ver tamam(r);', 'güvensiz { iz197_4=kgic_sayac(); }')
    ekle('ael_istisna', 'eğer num==13', 'eğer num==13 { iz197_5=kg_oku64(sp); kg_yaz64(sp,0); }')
    return s


def derle(w, surum, izle=True):
    # Gerçek tarifin birleştirme ve bağlama seçeneklerini aynen uygula.
    tarif = subprocess.check_output(['make', '-j1', '-n', 'calistir_kem_os_arm'], text=True)
    satir, = [l for l in tarif.splitlines() if l.startswith('cat ') and l.endswith('/kem_os_comb.kem')]
    def getir(p):
        if surum and p.endswith(('kem_surec_hw.kem', 'kem_fd_hw.kem', 'kem_vfs_hw.kem')):
            return subprocess.check_output(['git', 'show', surum+':'+p])
        return Path(p).read_bytes()
    p = w/'kem_os_comb.kem'
    p.write_bytes(b''.join(getir(a) for a in satir.split()[1:-2]))
    subprocess.run(['python3', 'test/x86_heap_bagla.py', '--arm', p], check=True)
    if izle:
        p.write_text(isaretle(p.read_text(encoding='utf-8')), encoding='utf-8', newline='')
    son = 'llvm-objcopy -O binary build/kem_os.elf build/kem_os.img'
    komut = tarif[tarif.index('./build/kemgu --llvm --tahliye --mimari arm64 build/kem_os_comb.kem'):tarif.index(son)+len(son)]
    komut = komut.replace('build/kem_os', str(w/'kem_os'))
    ilk, kalan = komut.split('\nclang ', 1)
    subprocess.run(['bash', '-ec', ilk], check=True)
    if izle:
        # Sadece QMP okuyor. LLVM kullanılmayan iç sayaçları silebilir.
        ir = w/'kem_os.ll'
        veri = ir.read_bytes()
        for i in range(7):
            ad = f'@iz197_{i} = '.encode()
            assert veri.count(ad+b'internal global') == 1
            veri = veri.replace(ad+b'internal global', ad+b'global')
        ir.write_bytes(veri)
    subprocess.run(['bash', '-ec', 'clang '+kalan], check=True)


def olc(w, imaj, elf):
    # İlk yönerge CNTVCT_EL0'ı okur. SVC, zamanı ölçüm çekirdeğine taşır.
    b = bytearray(elf)
    bas = struct.unpack_from('<Q', b, 24)[0]
    ph = struct.unpack_from('<Q', b, 32)[0]
    ofset, adres = struct.unpack_from('<QQ', b, ph+8)
    assert adres == bas and ofset >= 4096
    subprocess.run(['clang', '-target', 'aarch64-none-elf', '-c', '-x', 'assembler', '-', '-o', w/'ilk.o'],
                   input=b'mrs x0,cntvct_el0\nmov x8,#13\nsvc #0\n', check=True)
    subprocess.run(['llvm-objcopy', '-O', 'binary', w/'ilk.o', w/'ilk.bin'], check=True)
    b[ofset:ofset+12] = (w/'ilk.bin').read_bytes()
    alan = [simge(imaj, f'iz197_{i}') for i in range(7)]
    with kabuk_ac(w/'q', imaj, dosyalar={'bin': {'bos.elf': bytes(b)}}, ek=('-no-reboot',)) as (c, q, _):
        assert q.call('query-kvm')['enabled']
        os.sched_setaffinity(q.call('query-cpus-fast')[0]['thread-id'], {12})
        sonuc = []
        for _ in range(17):
            c.komut('baslat bos', b'')
            c.komut('sonuc', b'0\n')
            a, u, v, k, y, z, hz = [sayac(q, w, p) for p in alan]
            assert a <= (u or a) <= v <= y <= z and k <= y-v
            sonuc.append([round(t*1e9/hz) for t in ((u or a)-a, v-(u or a), k, y-v-k, z-y, z-a)])
        print(imaj, len(b), 'bilgi okuma kopya eşleme ilk toplam (ns)')
        print('ilk', sonuc[0], 'tekrar', list(map(median, zip(*sonuc[1:]))))


if __name__ == '__main__':
    with TemporaryDirectory(dir='build', prefix='as197-') as td:
        w = Path(td).resolve()
        derle(w, sys.argv[1] if len(sys.argv)>1 else '')
        olc(w, w/'kem_os.img', programlar(w)['bos.elf'])
