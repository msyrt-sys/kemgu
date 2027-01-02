"""Eğri ve şifre kitaplığını düz C'yle (duz.c) karşılaştırır.

  kapi.py                          kapı: vektörler + rastgele eşlik
  kapi.py esle ADET [TOHUM]        daha çok rastgele örnek
  kapi.py iz                       sabit süre kanıtı (AArch64 Linux): yerel kod ve x86_64 için eniyilenmiş IR
  kapi.py sure                     süre tablosu (düz C; --sodium ile sağlayıcı)
  --eski REV                       o sürümdeki kitaplık da aynı derleyiciyle kurulur ve karşılaştırılır
"""
from pathlib import Path
import argparse, os, platform, re, shutil, subprocess as sp, sys, tempfile

KOK = Path(__file__).resolve().parent
DEPO = KOK.parent.parent


def kitaplik(d, ad, derleyici, rev=None):
    """Sarmayı ve kitaplığı kendi çalışma ortamıyla bir .so yap."""
    agac = d / ad
    if rev:
        (agac / 'stdlib').mkdir(parents=True)
        for p in sp.check_output(['git', 'ls-tree', '-r', '--name-only', rev, 'stdlib/kripto', 'drivers'], cwd=DEPO, text=True).split():
            if not p.endswith('.kem'):
                continue
            (agac / p).parent.mkdir(parents=True, exist_ok=True)
            (agac / p).write_bytes(sp.check_output(['git', 'show', rev + ':' + p], cwd=DEPO))
    else:
        for k in ('stdlib/kripto', 'drivers'):
            shutil.copytree(DEPO / k, agac / k, ignore=lambda d, a: [x for x in a if not (Path(d) / x).is_dir() and not x.endswith('.kem')])
    shutil.copy(KOK / 'sarma.kem.in', agac / 'sarma.kem')
    ll = agac / 'sarma.ll'
    ll.write_bytes(sp.check_output([derleyici, '--llvm', 'sarma.kem'], cwd=agac, timeout=60))
    return bagla(ll, agac / 'sarma.so', '-O3')


def bagla(girdi, so, *ek):
    pic = [] if os.name == 'nt' else ['-fPIC', '-Wl,-Bsymbolic']
    sp.run(['clang', *ek, *pic, '-shared', '-Wno-override-module', '-I' + str(DEPO / 'runtime'), girdi,
            DEPO / 'runtime/kdl_runtime.c', '-lm', '-pthread', '-o', so], check=True, timeout=300)
    return so


def x86_iri(d, derleyici):
    """x86_64 için eniyilenmiş IR'ı AArch64 arka ucuyla kur: orta kat gizliye bağlı dal, seçim ya da adres ürettiyse iz ayrılır."""
    ll = sp.check_output([derleyici, '--mimari', 'x86_64', '--llvm', 'sarma.kem'], cwd=d / 'yeni', timeout=60).decode()
    (d / 'x.ll').write_text(re.sub(r'(?m)^target .*$', '', ll), encoding='utf-8')
    for ek in ([], ['-march=x86-64-v3']):
        ad = 'x86' + '-v3' * len(ek)
        ir = sp.check_output(['clang', '-target', 'x86_64-linux-gnu', *ek, '-fPIC', '-O3', '-w', '-S', '-emit-llvm', '-x', 'ir', d / 'x.ll', '-o', '-'],
                             timeout=120).decode()
        ir = re.sub(r'(?m)^target .*$', '', ir)
        ir = re.sub(r'"(target-cpu|target-features|tune-cpu)"="[^"]*"', '', ir).replace('"lfence"', '"csdb"')
        (d / (ad + '.ll')).write_text(ir, encoding='utf-8')
        sp.run(['llc', '-O2', '-relocation-model=pic', '-mtriple=aarch64-linux-gnu', '-filetype=obj', d / (ad + '.ll'), '-o', d / (ad + '.o')],
               check=True, timeout=120)
        yield ad, bagla(d / (ad + '.o'), d / (ad + '.so'), '-O2')


KONUK_SARMA = """
çıplak işlev kem_uart_bayt(b: tam32) { iken doğru { } }
çıplak işlev kdl_mimari_dizi_oob(i: tam32, boyut: tam32) { iken doğru { } }
çıplak işlev kdl_panik(m: metin) { kem_panik(m); }
işlev kullanici_main(argc: tam64, argv: tam64) -> tam64 { ver 0; }
"""


def konuk(d, derleyici):
    """Aynı kitaplık, KEMGU-OS kullanıcı ELF'inin çalışma zamanı ve bayraklarıyla (tests/qemu/surec_elf.py); yerelde koşar."""
    sys.path.insert(0, str(DEPO / 'tests/qemu'))
    from surec_elf import kullanici_bayraklari
    kaynak = d / 'konuk.kem'
    rt = [(DEPO / 'runtime' / a).read_text(encoding='utf-8') for a in ('kem_heap.kem', 'kem_dizi_genis.kem', 'kem_tur.kem')]
    sarma = (KOK / 'sarma.kem.in').read_text(encoding='utf-8').replace('genel işlev s_', 'dışa işlev s_')
    kaynak.write_text('\n'.join([*rt, KONUK_SARMA, sarma]), encoding='utf-8')
    ham = sp.check_output([derleyici, '--llvm', '--mimari', 'arm64', kaynak], cwd=DEPO, timeout=120)
    ir = sp.check_output(['awk', '-f', DEPO / 'test/strip_defined_declares.awk'], input=ham).decode()
    for yetenek in ('mul i128', '@kdl.alk.', '@kdl.gen('):   # eniyilemeler açık değilse iz boşa ölçer
        assert yetenek in ir, 'konuk IR\'ında yok: ' + yetenek
    (d / 'konuk.ll').write_text(re.sub(r'(?m)^target .*$', '', ir), encoding='utf-8')
    (d / 'kur.c').write_text('#include <stdint.h>\nvoid kem_heap_kur(int64_t, int64_t);\nstatic _Alignas(4096) char h[1 << 24];\n'
                             '__attribute__((constructor)) static void kur(void) { kem_heap_kur((intptr_t)h, (intptr_t)h + (int64_t)sizeof h); }\n')
    sp.run(['clang', '-target', 'aarch64-linux-gnu', '-ffreestanding', '-O2', *kullanici_bayraklari(True), '-fPIC', '-shared', '-nostdlib', '-w',
            '-Wl,-Bsymbolic', d / 'kur.c', '-x', 'ir', d / 'konuk.ll', '-o', d / 'konuk.so'], check=True, timeout=300)
    return d / 'konuk.so'


def iz(d, so, derleyici, tam):
    if platform.machine() not in ('aarch64', 'arm64') or sys.platform != 'linux':
        print('iz ölçümü yalnız AArch64 Linux konağında yapılır; bu konakta YAPILMADI')
        return
    exe = d / 'iz'
    sp.run(['clang', '-O2', '-Wall', '-Wextra', KOK / 'iz.c', '-o', exe, '-ldl'], check=True, timeout=60)
    for ad, s in [('yerel', so), ('konuk', konuk(d, derleyici)), *(x86_iri(d, derleyici) if tam else [])]:
        print('---', ad, flush=True)
        sp.run([exe, s, '4' if tam else '2'], check=True, timeout=600)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('is_', nargs='?', default='kapi', choices=['kapi', 'esle', 'sure', 'iz'])
    p.add_argument('sayi', nargs='*', type=int)
    p.add_argument('--eski')
    p.add_argument('--sodium', action='store_true')
    p.add_argument('--kemgu', default=str(DEPO / 'build/kemgu'))
    a = p.parse_args()
    (DEPO / 'build').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEPO / 'build', prefix='kripto-hiz-') as td:
        d = Path(td)
        so = [kitaplik(d, 'yeni', a.kemgu)]
        if a.eski:
            so.append(kitaplik(d, 'eski', a.kemgu, a.eski))
        kos = d / 'kos'
        sp.run(['clang', '-O3', '-Wall', '-Wextra', KOK / 'kos.c', '-I' + str(KOK), '-o', kos] + ([] if os.name == 'nt' else ['-ldl']) +
               (['-DSODIUM', '-l:libsodium.so.23'] if a.sodium else []), check=True, timeout=120)
        if a.is_ == 'kapi':
            sp.run([kos, 'vektor', so[0]], check=True, timeout=300)
            sp.run([kos, 'esle', '1500', '1', *so], check=True, timeout=600)
            iz(d, so[0], a.kemgu, False)
        elif a.is_ == 'iz':
            iz(d, so[0], a.kemgu, True)
        elif a.is_ == 'esle':
            sp.run([kos, 'esle', str(a.sayi[0]), str((a.sayi + [1])[1]), *so], check=True)
        else:
            sp.run([kos, 'sure', *so], check=True, timeout=600)


if __name__ == '__main__':
    try:
        main()
    except sp.CalledProcessError as e:
        print('KIRMIZI', e, file=sys.stderr)
        sys.exit(1)
