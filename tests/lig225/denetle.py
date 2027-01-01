"""Kapıların IR izi, panik sırası ve örtüşen dizilerin son içeriği."""
from pathlib import Path
import os
import re
import subprocess as sp
import sys
import tempfile

KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent/'lig680'))
from uretec import bicim225, KAPALI
from rastgele import ASAN, aracla, cc, yaz, kosum, RUNTIME

KORPUS = Path('test/cg_korpus/cg_lig225.kem')
IZ = {
    'ofset': 'icmp slt i64', 'maske': 'icmp sgt i64',
    'satir': 'add nsw i32', 'toplu': '%dtbb', 'cift': 'getelementptr double, ptr',
    'indirgeme': 'urem i32', 'agac': '$bas(', 'paket': 'icmp slt i64',
    'gom': ') alwaysinline',   # Gömmeyi `yaprak_gom` seçer: tek sabitli çağrı LLVM'e kalır.
    'kirp': '@llvm.smax.i32', 'azalan': 'ptrtoint ptr',
}


def uret(derleyici, d, s):
    f = d/'p.kem'
    yaz(f, s)
    p = sp.run([derleyici, '--llvm', '--tahliye', f], check=True, capture_output=True,
               timeout=60, encoding='utf-8')
    if not p.stdout.startswith('target triple'):
        raise ValueError(p.stdout[:300])
    return p.stdout


# Ana daldaki artış kuralı bunları da haklı olarak alır: kapı son + adım toplamını 64 bitte sorar, adresi alınan ad elenir.
GENIS = {'satir_guvensiz', 'satir_kuresel', 'satir_adim'}
DILIM = '''işlev kes(d: Dizi<tam32>, i: tam32, son: tam32) -> tam32 {
    değişken a = 1; değişken b = 0;
    iken i < son { a = (a+d[i])%65521; b = (b+a)%65521; i = i+1; }
    ver a^b;
}
işlev satir(u: Dizi<tam32>, d: Dizi<tam32>, v: Dizi<tam32>, y: Dizi<tam32>, i: tam32, n: tam32) {
    iken i < n {
        değişken j = u[i]; değişken t = 0;
        iken j < u[i+1] { t = t+v[d[j]]; j = j+1; }
        y[i] = t; i = i+1;
    }
}
işlev main() -> tam32 {
    değişken u: Dizi<tam32> = [0]; değişken d: Dizi<tam32> = []; değişken y: Dizi<tam32> = [];
    değişken i = 0;
    iken i < 200000 { dizi_ekle(d,i); dizi_ekle(u,i+1); dizi_ekle(y,0); i = i+1; }
    değişken t = 0; i = 0;
    iken i < 200000 { t = t^kes(d,i,i+8); i = i+8; }
    i = 0;
    iken i < 200000 { satir(u,d,d,y,i,i+1); i = i+1; }
    yazdir_tam(y[199999]); yazdir_tam(t);
    ver 0;
}
'''


def dilim(derleyici, d):
    """Dizinin küçük dilimini gezen döngü bütün diziyi taramaz: iş n^2 olmaz."""
    yaz(d/'dilim.ll', uret(derleyici, d, DILIM))
    cc('-O2', d/'dilim.ll', RUNTIME, '-lm', '-o', d/'dilim')
    once = os.times()
    sp.run([d/'dilim'], check=True, capture_output=True, timeout=60)
    sure = os.times().children_user-once.children_user
    # Doğrusal iş 0,01 sn altında, n^2 iş 5 sn üstünde.
    if sure > 1:
        raise AssertionError(('dilim', sure))
    print(f'dilim {sure:.2f} sn')


def kontrol(ir, olumsuz):
    govde = dict(re.findall(r'^define [^@\n]+@(\w+)\(.*?\{\n(.*?)^}', ir, re.S | re.M))
    for ad in [*IZ, *olumsuz]:
        iz = IZ[ad.split('_')[0]]
        var = iz in govde[ad]
        # Eski tek yönlü artış kapısı da aynı karşılaştırmayı üretir.
        if ad.startswith('ofset'):
            var = govde[ad].count(iz) == 5
        if var != (ad in GENIS or ad in IZ and ad != 'gom'):
            raise AssertionError((ad, iz))
    # Başlık genişliği, alt/üst uçlar, iki yönde uzaklık, iki ayrı
    # tarama ve özgün denetimli yol. Sadece sonuç eşliği bunları görmez.
    say = {
        'ofset': {'icmp sge i64': 5, 'icmp sle i64': 2, 'getelementptr i32, ptr': 5},
        'maske': {'icmp sgt i64': 1, 'getelementptr i32, ptr': 2},
        'satir': {'add nsw i32': 1, 'icmp sle i64': 2, ', 2147483647': 1},
        'toplu': {'phi i64': 2, 'icmp uge i64': 6, 'icmp ult i64': 4, 'icmp sgt i64': 2,
                  'ptrtoint ptr': 4, 'icmp slt i64': 3, 'icmp sge i64': 3, 'xor i1': 2,
                  'call i1 @kdl.gen': 5, '!prof': 4},
        'cift': {'icmp sge i64': 17, 'icmp slt i64': 14, 'icmp sle i64': 13,
                 'getelementptr double, ptr': 5, 'fadd double': 4},
        'indirgeme': {'icmp ult i64': 3, 'urem i32': 2, 'srem i32': 2, 'phi i64': 1, 'icmp uge i64': 1},
        'paket': {'icmp slt i64': 1, 'getelementptr i32, ptr': 3, 'zext i32': 1},
        'azalan': {'icmp slt i64': 3, 'icmp uge i64': 2, 'icmp sgt i64': 1, 'ptrtoint ptr': 2},
    }
    for ad, kosullar in say.items():
        for iz, n in kosullar.items():
            if govde[ad].count(iz) != n:
                raise AssertionError((ad, iz, n, govde[ad].count(iz)))
    for ad, desen in [('maske', r'icmp sgt i64 %\d+, 3\n'),
                      ('satir', r'add nsw i32 %\d+, 1\n  store i32 %\d+, ptr %\d+\n  br label'),
                      ('indirgeme', rf'icmp uge i64 %\d+, {2**31+1-17}\n'),
                      ('indirgeme', r'icmp ult i64 %\d+, 17\n.*icmp ult i64 %\d+, 23\n'),
                      ('kirp', r'@llvm.smin.i32\(i32 %\d+, i32 7\).*@llvm.smax.i32\(i32 %\d+, i32 -5\)'),
                      ('paket', r'zext i32 %\d+ to i64\n  %\d+ = add i64 %\d+, 2\n'),
                      ('toplu', r'select i1 %\d+, i64 %\d+, i64 2147483647\n'),
                      ('toplu', r'add i64 %\d+, 1\n  %\d+ = sub i64'),
                      # Tarama yalnız boy tur sayısıyla orantılıysa: 32 kat öğe, 4 kat satır ucu.
                      ('toplu', r'add i64 %\d+, 16\n  %\d+ = sext i32 %\d+ to i64\n  %\d+ = mul i64 %\d+, 32\n  %\d+ = icmp sle i64.*mul i64 %\d+, 4\n  %\d+ = icmp sle i64'),
                      ('indirgeme', r'add i64 %\d+, 16\n  %\d+ = sext i32 %\d+ to i64\n  %\d+ = mul i64 %\d+, 4\n  %\d+ = icmp sle i64'),
                      ('azalan', r'sub i64 0, %\d+\n'),
                      ('azalan', r'icmp sgt i64 %\d+, 0\n')]:
        if not re.search(desen, govde[ad], re.S):
            raise AssertionError((ad, desen))


def program():
    kod = KORPUS.read_text(encoding='utf-8').split('işlev main')[0]
    s, adlar = bicim225(kod)
    return s.replace('\nişlev ', '\ndışa işlev '), adlar


def degerler():
    u, v = 1, 0
    for x in (2, 4, 8):
        u = (u+x) % 17
        v = (v+u) % 23
    # toplu'da ilk satır 2+4, ikinci satır (4+8)+(8+2).
    kok = 2+4
    return [3, 2, 4+8+8+2, 1, 2+3, v*100+u, 8+4+3*kok, 3, 1, 3, 0, 2, 2]


def dene(derleyici, d, hizli=False):
    s, adlar = program()
    acik = uret(derleyici, d, s)
    kontrol(acik, adlar)
    if hizli:
        return
    print(len(IZ), 'olumlu,', len(adlar), 'olumsuz IR izi', flush=True)
    yaz(d/'ana.ll', uret(derleyici, d, KORPUS.read_text(encoding='utf-8')))
    cc('-O3', d/'ana.ll', RUNTIME, '-lm', '-o', d/'ana')
    rc, cikti, hata = kosum(d/'ana', 0)
    if rc != 42 or hata or list(map(int, cikti.splitlines())) != degerler():
        raise ValueError((rc, cikti, hata))
    print('13 değer eşit, çıkış 42')
    dilim(derleyici, d)
    kapali = uret(derleyici, d, s+KAPALI)
    if 'add nsw i32' in kapali or '%dtbb' in kapali or '@llvm.smax.i32' in kapali:
        raise ValueError('Kapalı kopyada kural izi')
    sonuc = []
    for ad, ir, sec in [('eski', kapali, ['-O1']), ('yeni', acik, ['-O3']), ('asan', acik, ASAN)]:
        ll = d/(ad+'.ll')
        yaz(ll, ir)
        if ad == 'asan':
            ll = aracla(ll)
        cc(*sec, ll, KOK/'kosucu.c', RUNTIME, '-lm', '-o', d/ad)
        p = sp.run([d/ad], capture_output=True, timeout=30, check=True,
                   env=dict(os.environ, KEMGU_TAHLIYE_ESIK='0', ASAN_OPTIONS='detect_leaks=0:handle_abort=0'))
        veri = p.stdout
        # Başlıktan sonra 80 tam32 ve 32 kesirli64. Satır sonu veride de bulunabilir.
        bas = 0
        panik = [0]*len(IZ)
        for f in range(len(IZ)):
            for t in range(154):
                son = veri.index(b'\n', bas)
                no, tur, sinyal, _ = map(int, veri[bas:son].split())
                if (no, tur) != (f, t) or sinyal not in (0, 6):
                    raise ValueError((no, tur, sinyal))
                panik[f] += bool(sinyal)
                bas = son+1+80*4+32*8
        if bas != len(veri) or min(panik) == 0 or max(panik) == 154 or not p.stderr:
            raise ValueError((bas, len(veri), panik))
        sonuc.append((veri, p.stderr))
        if sonuc[-1] != sonuc[0]:
            raise AssertionError((ad, 'Çıktı, panik ya da önceki yazılar farklı'))
        print(ad, len(IZ), '× 154, panik', panik, flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir='build', prefix='lig225-') as td:
        dene(sys.argv[1] if len(sys.argv)>1 else 'build/kemgu', Path(td))
    print('LIG225 OK')
