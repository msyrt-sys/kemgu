"""Konuk eniyilemelerinin (D-1640…) davranışı: çalışma zamanı ile deney.kem.in tek birim olur, konakta -O0 ve -O2 koşar.

  kapi.py [DERLEYICI]              kapı
  kapi.py [DERLEYICI] --bozma      her kural için bozma: hepsi kırmızı vermeli
"""
from pathlib import Path
import os, platform, re, subprocess as sp, sys, tempfile

KOK = Path(__file__).resolve().parent
DEPO = KOK.parent.parent
RT = ('kem_heap.kem', 'kem_dizi_genis.kem', 'kem_tur.kem', 'mimari/x86_64/kullanici/kem_metin_elf.kem')
EK = """
çıplak işlev kem_uart_bayt(b: tam32) { iken doğru { } }
çıplak işlev kdl_mimari_dizi_oob(i: tam32, boyut: tam32) { iken doğru { } }
çıplak işlev kdl_panik(m: metin) { kem_panik(m); }
"""
ARM = platform.machine() in ('aarch64', 'arm64')
KONAK, YABAN = ('arm64', 'x86_64') if ARM else ('x86_64', 'arm64')
UCLU = {'arm64': 'aarch64-linux-gnu', 'x86_64': 'x86_64-linux-gnu'}
# C karşılığı bağlanacak işlevler birimden çıkar; LLVM sonsuz döngülü gövdeyi gömmesin.
DIS = ('kem_uart_bayt', 'kdl_mimari_dizi_oob')


def birim(d, derleyici, kaynak_boz=None, ir_boz=None, mim=KONAK):
    metin = '\n'.join([*((DEPO / 'runtime' / a).read_text(encoding='utf-8') for a in RT), EK, (KOK / 'deney.kem.in').read_text(encoding='utf-8')])
    metin = metin.replace('@MIMARI@', mim).replace('@CAGRI@', 'bl' if mim == 'arm64' else 'call')
    if kaynak_boz:
        metin = degis(metin, *kaynak_boz)
    (d / 'b.kem').write_text(metin, encoding='utf-8')
    ham = sp.check_output([derleyici, '--llvm', '--mimari', {'x86_64': 'x86_64-none'}.get(mim, mim), d / 'b.kem'], cwd=DEPO, timeout=100)
    ir = sp.check_output(['awk', '-f', DEPO / 'test/strip_defined_declares.awk'], input=ham).decode()
    for ad in DIS:
        ir, n = re.subn(r'(?ms)^define [^\n]*@' + ad + r'\(([^)]*)\)[^\n]*\{\n.*?^\}\n',
                        lambda m: 'declare void @%s(%s)\n' % (ad, re.sub(r' %\w+', '', m[1])), ir)
        assert n == 1, (ad, n)
    if ir_boz:
        ir, n = re.subn(*ir_boz, ir)
        assert n, 'bozma uygulanamadı: ' + ir_boz[0]
    return re.sub(r'(?m)^target .*$', '', ir)


def degis(s, eski, yeni):
    assert s.count(eski) >= 1, 'bozma uygulanamadı: ' + eski
    return s.replace(eski, yeni)


def yapi(ir):
    """Eniyilemeler gerçekten açık mı: davranış tek başına bunu göstermez."""
    for iz in ('mul i128', '@kdl.veri(', '@kdl.eklk.', '@kdl.gen(', 'call ptr @kdl_metin_biriktir(', 'call ptr @kdl_metin_dort_r(', '@kdl_bolge_dongu('):
        assert iz in ir, "IR'da yok: " + iz
    assert re.search(r'(?m)^define internal [^\n]*@topla\(', ir), 'topla iç simge değil'
    for ad in ('kullanici_main', 'asmden_cagrilan'):
        assert re.search(r'(?m)^define (?!internal)[^\n]*@' + ad + r'\(', ir), ad + ' iç simge olmuş'


def nesne(d, ir, o, mim):
    (d / 'b.ll').write_text(ir, encoding='utf-8')
    sp.run(['clang', '-w', '-target', UCLU[mim], '-ffreestanding', '-fno-pic', '-' + o, '-x', 'ir', '-c', d / 'b.ll', '-o', d / 'b.o'], check=True, timeout=100)


def kur(d, ir, o):
    nesne(d, ir, o, KONAK)
    ad = [x for a in ('memcpy', 'memmove', 'memset', 'malloc', 'free', 'calloc', 'realloc') for x in ('--redefine-sym', f'{a}=k_{a}')]
    sp.run(['llvm-objcopy', *ad, d / 'b.o', d / 'k.o'], check=True)
    sp.run(['clang', '-w', '-O1', '-fno-pic', '-no-pie', KOK / 'kos.c', d / 'k.o', '-o', d / ('kos_' + o)], check=True, timeout=100)
    return d / ('kos_' + o)


def vakalar():
    for ad in ('bellek', 'yuva', 'ust', 'metin'):
        yield [ad], 0, ''
    for is_ in range(4):
        yield ['sinir', str(is_), '3'], 0, ('-1' if is_ == 1 else '12' if is_ == 3 else '6') + '\n'
        yield ['sinir', str(is_), '4'], 134, 'dizi sinir ihlali (i=%d, boyut=3)\n' % (-1 if is_ == 1 else 3)
    for esik in ('32768', '1'):
        yield ['kapali', '20000', esik], 0, ''


def kos(exe):
    hata = []
    for arg, rc, cikti in vakalar():
        try:
            r = sp.run([exe, *arg], stdout=sp.PIPE, stderr=sp.STDOUT, timeout=20)
            son = r.returncode, r.stdout.decode(errors='replace')
        except sp.TimeoutExpired:
            son = 'süre', ''
        if son != (rc, cikti):
            hata.append((' '.join(arg), *son))
    return hata


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith('--')]
    if sys.platform != 'linux':
        print('konuk eniyilemeleri yalnız Linux konağında koşar (mmap, ELF); bu konakta YAPILMADI')
        return
    derleyici = os.path.abspath(arg[0] if arg else DEPO / 'build/codegen')
    with tempfile.TemporaryDirectory(dir=DEPO / 'build', prefix='konuk-hiz-') as td:
        d = Path(td)
        ir = birim(d, derleyici)
        yapi(ir)
        n = 0
        for o in ('O0', 'O2'):
            h = kos(kur(d, ir, o))
            n += len(list(vakalar()))
            assert not h, (o, h)
        ir = birim(d, derleyici, mim=YABAN)
        yapi(ir)
        nesne(d, ir, 'O2', YABAN)
        print(f'yeşil: konuk eniyilemeleri, {n} koşum (-O0/-O2); {YABAN} yapısı ve derlemesi', flush=True)
        if '--bozma' in sys.argv:
            from bozma import BOZMALAR
            sessiz = 0
            for ad, kaynak, irb in BOZMALAR:
                boz = birim(d, derleyici, kaynak, irb)
                try:
                    yapi(boz)
                    h = kos(kur(d, boz, 'O2'))
                except AssertionError as e:
                    h = [e]
                print('kırmızı' if h else 'SESSİZ', ad, h[:2], flush=True)
                sessiz += not h
            assert not sessiz, sessiz


if __name__ == '__main__':
    main()
