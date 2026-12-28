"""Küçültme, nesne paylaşımı ve geçersizleştirme için gerçek LLVM girdileri."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from unittest.mock import patch

from cekirdek_ir import kucult
from deney_nesne import derle


def dene(w, derleyici):
    clang = shutil.which('clang')
    nm = shutil.which('llvm-nm')
    if not (clang and nm and shutil.which('opt')):
        sys.exit('ARM deney sınaması için clang, llvm-nm ve opt gerekli')
    w.mkdir()
    bas = w / 'bas.o'
    ir = w / 'cekirdek.ll'
    nesne = w / 'cekirdek.o'
    kaynak = w / 'deney.kem'
    kaynak.write_bytes(b'// 1\n')
    hedef = [clang, '-target', 'aarch64-unknown-none', '-ffreestanding', '-nostdlib']
    subprocess.run([*hedef[:3], '-x', 'assembler', '-c', '-', '-o', bas], check=True,
                   input=b'.weak zayif\nzayif: ret\nbl dis\n')
    ir.write_bytes(br'''define i32 @main() {
  call void asm sideeffect "nop\0Abl canli", ""()
  ret i32 0
}
define void @olu() {
  call void asm sideeffect "bl hayalet", ""()
  ret void
}
define void @canli() { ret void }
define void @hayalet() { ret void }
define void @zayif() { ret void }
define void @dis() { ret void }
@rapor = global i64 1
''')
    kucult(ir, [bas], ['rapor'])
    ham = ir.read_bytes()
    assert b'@olu(' not in ham and b'@hayalet(' not in ham
    assert ham.count(b'"no-builtin-calloc"') == 4

    def uret(beklenen, bayrak='-O2', d=derleyici):
        komut = [*hedef, bayrak, '-Wno-override-module', '-x', 'ir', ir, '-c', '-o', nesne]
        nesne.unlink(missing_ok=True)
        with patch('deney_nesne.subprocess.run', wraps=subprocess.run) as kos:
            derle(kaynak, d, ('arm64', False), ir, nesne, komut)
            assert kos.call_count == beklenen, (bayrak, beklenen, kos.call_count)
        return nesne.read_bytes()

    def dogrula():
        sim = subprocess.check_output([nm, '--defined-only', nesne], text=True)
        assert {'main', 'canli', 'zayif', 'dis', 'rapor'} <= {s.split()[-1] for s in sim.splitlines()}
        assert not subprocess.check_output([nm, '-u', nesne]).strip()

    depo = w / 'depo'
    depo.mkdir()
    with patch.dict(os.environ, KEMGU_ARM_DENEY_DEPO=str(depo), KEMGU_CEKIRDEK_ONBELLEK='1'):
        ilk = uret(1)
        dogrula()
        nesne.write_bytes(b'yerinde objcopy')
        assert uret(0) == ilk
        kayit, = depo.glob('*.o')
        kaynak.write_bytes(b'// 2\n')
        assert uret(1) == ilk
        kaynak.write_bytes(b'// 1\n')
        uret(1, '-O0')
        fark = w / 'derleyici'
        fark.write_bytes(Path(shutil.which(derleyici) or derleyici).read_bytes())
        uret(1, d=fark)
        uret(0, d=fark)
        with fark.open('ab') as f:
            f.write(b'\0')
        uret(1, d=fark)
        ir.write_bytes(ham.replace(b'i64 1', b'i64 2'))
        assert uret(1) != ilk
        ir.write_bytes(ham)
        assert uret(0) == ilk
        with patch.dict(os.environ, KEMGU_CEKIRDEK_ONBELLEK='0'):
            assert uret(1) == ilk
        ir.write_bytes(ham + b'; .incbin "veri"\n')
        uret(1)
        uret(1)
        ir.write_bytes(ham)
        kayit.write_bytes(ilk[:-1] + bytes([ilk[-1] ^ 1]))
        try:
            uret(0)
        except ValueError as e:
            assert 'Bozuk ARM deney nesnesi' in str(e)
        else:
            raise AssertionError('Yanlış nesne kabul edildi')
        ir.write_bytes(ham.replace(b'@canli(', b'@yanli('))
        uret(1)
        assert b'canli' in subprocess.check_output([nm, '-u', nesne])
        try:
            dogrula()
        except AssertionError:
            pass
        else:
            raise AssertionError('Eksik asm simgesi kabul edildi')
    print('ARM deney nesnesi OK. Kaynak, bayrak, derleyici, IR, bozuk nesne ve eksik simge sınandı.')


def ortak_dene(w, derleyici):
    # İki ayrı kapı dizini aynı nesneyi görür. Asıl boot verisine dokunma.
    kok = w.resolve() / 'ortak'
    d = Path(shutil.which(derleyici) or derleyici).resolve()
    clang = shutil.which('clang')
    for ad in ('boot', 'test', 'ag', 'parite'):
        (kok / ad).mkdir(parents=True)
    shutil.copy('test/strip_defined_declares.awk', kok / 'test')
    kaynak = kok / 'birlesik.kem'
    kaynak.write_bytes(b'// A')
    yardim = kok / 'boot/kabuk_yardim.dat'
    yardim.write_bytes(b'A')
    kilavuz = kok / 'boot/kilavuz.dat'
    kilavuz.write_bytes(b'X')

    def uret(kapi, adet):
        ir = kok / kapi / 'cekirdek.ll'
        ir.write_bytes(br'module asm ".incbin \22boot/kabuk_yardim.dat\22\0A.incbin \22boot/kilavuz.dat\22"')
        nesne = ir.with_suffix('.o')
        nesne.unlink(missing_ok=True)
        komut = [clang, '-target', 'aarch64-unknown-none', '-O2', '-Wno-override-module',
                 '-x', 'ir', ir, '-c', '-o', nesne]
        with patch('deney_nesne.subprocess.run', wraps=subprocess.run) as kos:
            derle(kaynak, d, ('arm64', True), ir, nesne, komut, ortak=True)
            assert kos.call_count == adet, (kapi, kos.call_count, adet)
        return nesne.read_bytes()

    once = Path.cwd()
    try:
        os.chdir(kok)
        with patch.dict(os.environ, KEMGU_CEKIRDEK_ONBELLEK_KOK=str(kok), KEMGU_TAM_TAKIM='1',
                        KEMGU_CEKIRDEK_ONBELLEK='1'):
            ilk = uret('ag', 1)
            assert uret('parite', 0) == ilk
            bir, = (kok / 'arm').glob('*.o')
            kaynak.write_bytes(b'// B')
            assert uret('parite', 1) == ilk
            assert uret('ag', 0) == ilk
            yardim.write_bytes(b'B')
            yeni = uret('ag', 1)
            assert yeni != ilk and uret('parite', 0) == yeni
            kilavuz.write_bytes(b'Y')
            son = uret('parite', 1)
            assert son not in (ilk, yeni)
            diger, = (p for p in (kok / 'arm').glob('*.o') if p.read_bytes() == son)
            # Geçerli başka bir nesne ve kendi damgası yanlış anahtarda reddedilmeli.
            for uzanti in ('.o', '.sha256'):
                ilk_yol = bir.with_suffix(uzanti)
                son_yol = diger.with_suffix(uzanti)
                son_yol.write_bytes(ilk_yol.read_bytes())
            try:
                uret('parite', 0)
            except ValueError as hata:
                assert 'Bozuk ARM deney nesnesi' in str(hata)
            else:
                raise AssertionError('Başka anahtarın damgası kabul edildi')
    finally:
        os.chdir(once)
    print('ARM ortak nesne OK. İki yön, kaynak ve iki gömülü veride tek bayt, yabancı damga.')


def toplu_elf(w, derleyici):
    import surec_elf

    ilk = w / 'merhaba.elf'
    ikinci = w / 'ikinci dosya.elf'
    surec_elf.derle(derleyici, Path('test/kullanici/merhaba.kem'), ilk)
    ham = ilk.read_bytes()
    ikinci.write_bytes(ham)
    surec_elf._isabetleri_denetle({ilk: 'ilk', ikinci: 'ikinci'})
    for bozuk, tani in ((ham[1:], 'ET_EXEC'),
                        (ham.replace(b'kdl_bolge_olustur', b'kdl_bolge_olustuX'), 'kdl_bolge_olustuX')):
        assert bozuk != ham
        ikinci.write_bytes(bozuk)
        try:
            surec_elf._isabetleri_denetle({ilk: 'ilk', ikinci: 'ikinci'})
        except ValueError as e:
            assert tani in str(e), str(e)
        else:
            raise AssertionError('İkinci ELF bozuk olduğu halde kabul edildi')
    print('Toplu ELF OK. İkinci dosyada bozuk başlık ve yasak simge reddedildi.')


if __name__ == '__main__':
    dene(Path(sys.argv[1]), sys.argv[2])
    if os.name == 'posix':
        ortak_dene(Path(sys.argv[1]), sys.argv[2])
    if os.name != 'nt':
        toplu_elf(Path(sys.argv[1]), sys.argv[2])
