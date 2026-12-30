"""ARM virt: konukta IR → ELF, QMP ile teslim, ikinci konukta ELF yürütme."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import argparse
import re
import struct
import subprocess

from arm_deney_derle import deney_derle
from arm_smp_kahin import makine
from bekle import bekle, vcpu_saati
from calisma_dizini import calisma_dizini
from dalga52_arm_token import BAS, SON, ORTAK, disk_yaz, nesne
from dalga53_arm_llvm import elf_derle, GIRIS, LLVM_HEAP
from dalga55_ir import hedef_retleri, olumsuzlar
from dalga55_korpus import KORPUS, konak
from dalga56_korpus import RED, kaynaklar
from dalga57_korpus import kaynaklar as yeni_kaynaklar
from dalga56_sinir import konak_panik, sinirlar
from ir_calisma import calistir, hazirla
from qemu_arm import hizlandirici
from smp_kahin import bellek

PARCA = Path('test/kullanici/parcalar')
TABAN = 0x54000000
# runtime/kem_mmu.kem KMMU_OZEL_PA + runtime/kem_elf.kem KELF_AS * KELF_2MB.
SAYFA = 0x47400000 + 4 * 2097152
# Havuzun başı tek yerde yazılıdır: giriş parçası.
HAVUZ = int(re.search(r'kem_heap_kur\((0x[0-9a-f]+),', (PARCA / 'ir_arm_giris.kem').read_text(encoding='utf-8'))[1], 16)
CIKTI = SAYFA + 0x541a0000 - TABAN


# Üretilen küçük programın havuzu: test/kullanici/parcalar/ir_arm_giris.kem.
IR_HEAP = HAVUZ


def bolumler(veri, havuz=IR_HEAP):
    tip, mimari, surum, giris, ph = struct.unpack_from('<HHIQQ', veri, 16)
    assert veri.startswith(b'\x7fELF\x02\x01\x01')
    assert (tip, mimari, surum, giris) == (2, 183, 1, TABAN)
    boy, n = struct.unpack_from('<HH', veri, 54)
    assert boy == 56 and 1 <= n <= 16 and ph + n * boy <= len(veri)
    for i in range(n):
        tur, izin, ofset, va, _, dosya, bellek_boy, _ = struct.unpack_from('<II6Q', veri, ph+i*boy)
        if tur == 1:
            assert izin in (4, 5, 6) and TABAN <= va <= va + bellek_boy <= havuz
            assert dosya <= bellek_boy and ofset + dosya <= len(veri)
            yield izin, ofset, va, dosya


def girdi_nesnesi(w, ad, kapasite):
    girdi = w / (ad + '.S')
    girdi.write_text(f'.section .rodata\n.balign 8\n.global ir_girdi\nir_girdi:\n.space {kapasite+8}\n',
                     encoding='utf-8')
    calistir('clang', '-target', 'aarch64-unknown-none', '-c', girdi, '-o', w / (ad + '.o'))
    return w / (ad + '.o')


def derle(w, d, kapasite=65536):
    arac = w / 'ir.kem'
    parcalar = [*ORTAK, PARCA / 'ir_elf.kem', PARCA / 'ir_arm64.kem', PARCA / 'ir_arm_giris.kem']
    sinir = f'sabit IR_GIRDI: tam64={kapasite};\n'.encode()
    arac.write_bytes(sinir + b'\n'.join(p.read_bytes() for p in parcalar) + hazirla(w, d, ORTAK, True))
    kod = nesne(w, d, arac, 'ir')
    girdi = girdi_nesnesi(w, 'girdi', kapasite)
    elf = w / 'ir.elf'
    calistir('ld.lld', '-m', 'aarch64linux', '-z', 'max-page-size=4096', '-T', 'linker/user-aarch64.ld',
             '--gc-sections', '-o', elf, kod, w / 'paket.o', girdi)
    return girdi_bul(elf, kapasite)


def girdi_bul(elf, kapasite=65536, havuz=IR_HEAP):
    adres, = re.findall(rb'^(\w+) R ir_girdi$', calistir('llvm-nm', elf), re.M)
    a = int(adres, 16)
    veri = elf.read_bytes()
    yer, = (ofset + a - va for izin, ofset, va, boy in bolumler(veri, havuz)
            if izin == 4 and va <= a and a + 8 + kapasite <= va + boy)
    return veri, yer


def calistir_elf(w, cekirdek, hiz, veri, uret=False, kip=b'ir', olc=None):
    w.mkdir()
    disk = w / 'disk.img'
    disk_yaz(disk, veri, b'', kip, b'KAYN')
    if kip == b'--llvm':
        with disk.open('r+b') as f:
            f.seek(3584+31)
            f.write(bytes([56]))
    with makine(w, cekirdek, None, 1, hiz, 3, disk=disk, netdev=None) as (q, p, seri):
        bitis = re.compile(SON + rb'\n(\d+)\n')
        # Yalnız seri çıktının büyümesi ilerlemedir. Zamanlayıcının
        # konuğu çalıştırmadığı aralıklar IR üretim süresine katılmaz.
        saat = vcpu_saati(q)
        bas = saat()
        ham = bekle(w.name, seri.read_bytes, lambda b: bitis.search(b) or b'ARM TOKEN HATA' in b,
                    sure=18, surec=p, ilerleme=len, saat=saat, bildirim=seri)
        if w.name == 'panik37-llvm':
            print(f'{w.name} vCPU={saat()-bas:.3f} sn seri={len(ham)}', flush=True)
        assert bitis.search(ham) and ham.count(BAS) == 1, (w, ham[-250:])
        cikti = ham.split(BAS+b'\n', 1)[1].split(SON+b'\n', 1)[0]
        kod = int(bitis.search(ham)[1])
        if olc is not None:
            olc(q, w)
        if uret and kod > 1:
            assert 4096 < kod <= 266240 and not cikti, (kod, cikti)
            elf = bellek(q, w, CIKTI, kod)
            assert list(bolumler(elf)) == [(5, 4096, TABAN, kod-4096)]
            return 0, elf
        if uret:
            assert not any(bellek(q, w, CIKTI, 64)), 'Ret sonrası ELF başlığı'
        return kod, cikti


def kos(w, d, sec, cekirdek=None):
    veri, yer = derle(w, d)
    calisma = w / 'kdl_runtime.o'
    calistir('cc', '-std=c11', '-O0', '-c', 'runtime/kdl_runtime.c', '-o', calisma)
    if cekirdek is None:
        cekirdek = deney_derle(w, 'dalga52_arm_token_konuk.kem', derleyici=Path(d))
    hiz = hizlandirici()
    yollar = [*KORPUS, *kaynaklar(w), *yeni_kaynaklar(w)]
    ret = []
    for ad, metin in RED.items():
        p = w / (ad + '.kem')
        p.write_text(metin, encoding='utf-8')
        ret.append(p)
    panik = []
    for i, metin in enumerate(sinirlar()):
        p = w / f'panik{i}.kem'
        p.write_text(metin, encoding='utf-8')
        panik.append(p)
    # Ön ucun salt okunur girdisi sıfır sonlu kaynak metni. IR çeviricisinin
    # 64 KiB tamponunu ikinci kez bağlama. ELF ve yığın sınırları değişmez.
    girdiler = [(p, p.read_bytes()) for p in [*yollar, *ret, *panik]]
    kapasite = max(len(src) for _, src in girdiler) + 1
    assert kapasite <= 65536
    kaynak = girdi_nesnesi(w, 'kaynak', kapasite)
    on, taban = girdi_bul(elf_derle(w, d, GIRIS, girdi=kaynak), kapasite, LLVM_HEAP)
    print('ARM56 kaynak kapasitesi', kapasite, 'IR kapasitesi', 65536, flush=True)
    ornek = subprocess.check_output(['build/codegen', '--llvm', '--mimari', 'arm64', KORPUS[1]])
    for ad, (girdi, tani) in hedef_retleri(ornek, b'aarch64', b'x86_64').items():
        arac = bytearray(veri)
        struct.pack_into('<Q', arac, yer, len(girdi))
        arac[yer+8:yer+8+len(girdi)] = girdi
        durum = calistir_elf(w / ('hedef-' + ad), cekirdek, hiz, arac, True)
        assert durum == (1, tani), (ad, durum[0], len(durum[1]))
    for ad, girdi in olumsuzlar(b'aarch64'):
        arac = bytearray(veri)
        struct.pack_into('<Q', arac, yer, len(girdi))
        arac[yer+8:yer+8+len(girdi)] = girdi
        kod, tani = calistir_elf(w / ('ret-' + ad), cekirdek, hiz, arac, True)
        m = re.fullmatch(rb'ir_elf: desteklenmeyen IR\n(\d+)\n([^\n]+)\n', tani)
        assert kod == 1 and m and int(m[1]) <= len(girdi) and m[2] in girdi, (ad, kod, tani)
    print('ARM56 dört hedef ve', len(list(olumsuzlar(b'aarch64'))), 'biçim reddi geçti', d, flush=True)
    def dene(girdi):
        # Kaynak ve çalışma zamanı salt okunur. Disk, QMP, UART ve konak
        # programı benzersiz kök adını taşır.
        p, src = girdi
        ir = subprocess.check_output(['build/codegen', '--llvm', '--mimari', 'arm64', p])
        assert 0 < len(ir) <= 65536
        assert 0 < len(src) < kapasite and 0 not in src
        derleyici = bytearray(on)
        derleyici[taban+8:taban+8+len(src)] = src
        kod, uretilen = calistir_elf(w / (p.stem + '-llvm'), cekirdek, hiz, derleyici, kip=b'--llvm')
        assert kod == 0 and uretilen == ir, (p, kod, len(uretilen), len(ir), uretilen[:100])
        # Yalnız salt okunur girdi alanı doldurulur. Çevirici tüm vakalarda aynı.
        arac = bytearray(veri)
        struct.pack_into('<Q', arac, yer, len(ir))
        arac[yer+8:yer+8+len(ir)] = uretilen
        kod, sonuc = calistir_elf(w / (p.stem + '-uret'), cekirdek, hiz, arac, True)
        if p in ret:
            assert kod == 1 and sonuc.startswith(b'ir_elf: desteklenmeyen IR\n'), (p, kod)
        else:
            assert kod == 0, (p, sonuc[:160])
            beklenen = (konak_panik if p in panik else konak)(w, p, calisma)
            gercek = calistir_elf(w / (p.stem + '-kos'), cekirdek, hiz, sonuc)
            assert gercek == beklenen, (p, gercek, beklenen)
        print('ARM56', d, p.stem, len(ir), len(sonuc), flush=True)
        return p.stem

    from parca208 import dogrula
    secilen = [(p, src) for p, src in girdiler if not sec or p.stem in sec]
    adlar = [p.stem for p, _ in secilen]
    if len(set(adlar)) != len(adlar):
        raise ValueError('ARM56 çalışma dizinleri çakışıyor')
    if os.environ.get('KEMGU_208_IS') == '2':
        with ThreadPoolExecutor(2) as havuz:
            biten = list(havuz.map(dene, secilen))
    else:
        biten = list(map(dene, secilen))
    dogrula(adlar, biten)
    sayi = len(biten)
    assert sayi == (len(set(sec)) if sec else len(yollar)+len(ret)+len(panik))
    print('DALGA56 ARM OK', d, hiz, sayi, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('derleyici')
    ap.add_argument('sec', nargs='*')
    a = ap.parse_args()
    with calisma_dizini(prefix='d56-arm-') as tmp:
        kos(Path(tmp).resolve(), a.derleyici, a.sec)
