"""Üç üretim kuralı, dışarıda kalan biçimler ve bağımsız çalışma sonucu."""
from pathlib import Path
import csv
import re
import struct
import subprocess as sp
import sys
import tempfile
from time import monotonic

KOK = Path(__file__).resolve().parent
ORNEK = KOK / 'ornek.kem.in'
RT = 'build/kdl_runtime.o'


def kos(*komut):
    return sp.run(komut, check=True, stdout=sp.PIPE, timeout=30,
                  encoding='utf-8').stdout


def govde(ir, ad):
    m = re.search(r'^define [^\n]*@' + re.escape(ad) + r'\(.*?^}', ir, re.M | re.S)
    if not m:
        raise ValueError(ad)
    return m[0]


def izler(ir):
    kat = govde(ir, 'kat276')
    ara = govde(ir, 'ara276')
    # Kapalı kipte eski hızlı kopya da yazk kullanabilir. Ek kopyada
    # hem eski doğrudan yazma hem de iki denetimli yol bulunur.
    return (bool(re.search(r'store i32 [^\n]*!tbaa !904', kat)) and
            kat.count('@kdl.alk.i32(') == 3 and kat.count('@kdl.yazk.i32(') == 1
            and '@kdl.yaz.i32(' in kat,
            '@yaz276$bas(' in govde(ir, 'yaz276'),
            '!llvm.loop !' in ara and '!"llvm.loop.unroll.count", i32 3' in ir)


def denetle(ir):
    if not all(izler(ir)):
        raise ValueError(('Eksik üretim', izler(ir)))
    bas = govde(ir, 'yaz276$bas')
    if (bas.count('@yaz276$bas(') != 2 or bas.count('@kdl.yazk.i32(') != 2
            or bas.count('@kdl.alk.i32(') != 4 or '@kdl.al.i32(' not in bas):
        raise ValueError('Özyineleme veya erişim sayısı')
    for ad in ('alk', 'yazk', 'al', 'yaz'):
        g = govde(ir, 'kdl.'+ad+'.i32')
        if 'icmp ult i32 %i, %n' not in g or 'call void @llvm.trap()' not in g:
            raise ValueError(ad)
    if re.search(r'\b(?:nsw|nuw)\b', ir):
        raise ValueError('Sarabilen işlem işaretlenmiş')


def panik(exe):
    for kip, ilk in [('a', 0), ('y', 0), ('k', 8)]:
        for n in range(ilk, 16):
            p = sp.run([exe, kip, str(n)], capture_output=True, timeout=4)
            # İlk sekiz birin toplamı 8. İkinci yarıya 1+8 yazılır.
            iz = [1]*16
            if kip != 'y':
                iz[ilk:n] = [9 if kip == 'k' else 2]*(n-ilk)
            hata = f'PANIK: dizi sınır ihlali (i={n}, boyut={n})\n'.encode()
            if (p.returncode, p.stdout, p.stderr) != (86, struct.pack('=16I', *iz), hata):
                raise ValueError((kip, n, p))


def sonuc(d, ir, kip, beklenen=0):
    ll = d/'kod.ll'
    ll.write_text(ir, encoding='utf-8', newline='')
    exe = d/'dene'
    exe.unlink(missing_ok=True)
    kos('clang', '-Wno-override-module', kip, ll, KOK/'kahin.c', RT, '-lm', '-o', exe)
    p = sp.run([exe], capture_output=True, timeout=5)
    if (p.returncode, p.stdout, p.stderr) != (beklenen, b'' if beklenen else b'12000\n', b''):
        raise ValueError(p)
    if not beklenen:
        panik(exe)


def tablo():
    def oku(ad):
        with (KOK.parents[1]/'docs/drivers'/ad).open(encoding='utf-8', newline='') as f:
            return list(csv.DictReader(f, delimiter='\t'))

    once = oku('codex276_taban.tsv')
    son = oku('codex276_lig.tsv')
    kahin = oku('codex217_lig.tsv')
    if len(son) != 102 or len({(r['iş'], r['boy']) for r in son}) != 102:
        raise ValueError('Eksik lig')
    kazanc = set()
    for t, k, c in zip(once, son, kahin, strict=True):
        if any(t[a] != k[a] or t[a] != c[a] for a in ('iş', 'boy', 'n', 'karma')):
            raise ValueError(k['iş'])
        if not (t['K_komut'] == t['T_komut'] == k['T_komut'] and t['C_komut'] == k['C_komut']):
            raise ValueError('Taban sayacı')
        for kol in 'TC':
            for alan in ('ns', 'KiB', 'komut'):
                x, y = int(k['K_'+alan]), int(k[kol+'_'+alan])
                if min(x, y) <= 0 or k['K/'+kol+'_'+alan] != f'{x/y:.4f}':
                    raise ValueError((k['iş'], alan))
        if int(k['K_komut']) > int(k['T_komut']):
            raise ValueError(('Komut artışı', k['iş']))
        if k['boy'] == '2' and 100*int(k['K_komut']) <= 97*int(k['T_komut']):
            kazanc.add(k['iş'])
    if not {'kara', 'sudoku', 'seyrek', 'carp', 'oncelik', 'olay'} <= kazanc:
        raise ValueError(kazanc)


def kapi(d, ikili):
    tablo()
    kod = ORNEK.read_text(encoding='utf-8')
    kos(ikili, '--check', ORNEK)
    ir = kos(ikili, '--llvm', ORNEK)
    denetle(ir)
    for hedef in ('arm64', 'x86_64-none'):
        if any(izler(kos(ikili, '--llvm', '--mimari', hedef, ORNEK))):
            raise ValueError(hedef)
    f = d/'ikiz.kem'
    for i, a, b in [
            (0, 'z[i+n] = t;', 'eğer i >= 0 { z[i+n] = t; }'),
            (1, 'yaz276(a, b, n-1)', 'yaz276(b, a, n-1)'),
            (1, 'yaz276(a, b, n-1)', 'yaz276(a, a, n-1)'),
            (1, 'a[n] = a[n] + t;', 'dizi_ekle(b, t); a[n] = a[n] + t;'),
            (1, 'a[n] = a[n] + t;', 'a = b; a[n] = a[n] + t;'),
            (2, 'eğer a[i] == 7 { ver i; }', '')]:
        if kod.count(a) != 1:
            raise ValueError(a)
        f.write_text(kod.replace(a, b), encoding='utf-8', newline='')
        kos(ikili, '--check', f)
        if izler(kos(ikili, '--llvm', f)) != tuple(j != i for j in range(3)):
            raise ValueError(b)
    for ek in ('gerçekzamanlı işlev rt276() -> tam32 { ver 0; }',
               'işlev giz276(x: sabitsüre<tam32>) -> sabitsüre<tam32> { ver x; }'):
        f.write_text(kod+ek+'\n', encoding='utf-8', newline='')
        if any(izler(kos(ikili, '--llvm', f))):
            raise ValueError(ek)
    for kip in ('-O0', '-O3'):
        sonuc(d, ir, kip)
    # Tek tarafı boz. Geçerli ikili, tam olarak arama sonucu sınamasında düşmeli.
    f.write_text(kod.replace('a[i] == 7', 'a[i] == 8'), encoding='utf-8', newline='')
    sonuc(d, kos(ikili, '--llvm', f), '-O3', 14)
    print('102 satır, 3 üretim, 6 ikiz, 4 kapalı kip, 2 × 12000 girdi, 2 × 40 panik, KIRMIZI arama 14')


if __name__ == '__main__':
    bas = monotonic()
    with tempfile.TemporaryDirectory(dir='build', prefix='lig276-') as td:
        kapi(Path(td), sys.argv[1] if len(sys.argv) > 1 else 'build/kemgu')
    print(f'LIG276 OK {monotonic()-bas:.2f} s')
