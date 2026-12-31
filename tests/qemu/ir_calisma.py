"""Kullanıcı çalışma zamanını ir.elf içine bağla. Konukta yalnız izinli simgeler çözülür."""
from pathlib import Path
import re
import shutil
import subprocess

from surec_elf import ir_nesne, kullanici_bayraklari

# Yalnız bu girişler bağlayıcının kökü ve konuk çağrı hedefi olabilir.
BOLGE = {'kdl_bolge_olustur': 1, 'kdl_global_bolge_al': 2,
         'kdl_bolge_serbest': 3, 'kdl_bolge_ayir': 4, 'malloc': 5,
         'kdl_yetki_olustur': 6, 'kdl_yetki_geri_al': 6,
         'kdl_kanal_al': 7, 'kdl_kanal_gonder': 7, 'kdl_kanal_serbest': 7}
GIRISLER = (
    'kdl_metin_uzunluk', 'kdl_metin_bayt', 'kdl_metin_esit', 'kdl_metin_kes',
    'kdl_metin_birlestir', 'kdl_tam_metin', 'kdl_kod_metin',
    'kdl_yazdir_metin', 'kdl_yazdir_hata',
    *BOLGE, 'kdl_kanal_olustur',
    'kdl_dizi_olustur', 'kdl_dizi_boyut', 'kdl_dizi_kapasite_ayarla',
    *(f'kdl_dizi_{islem}_{tur}' for tur in ('tam', 'tam64', 'ptr', 'yapi')
      for islem in ('ekle', 'al', 'yaz')),
)
TUR = {'ptr': 65, 'void': 0, **{f'i{n}': n for n in (1, 8, 16, 32, 64)}}


def calistir(program, *args):
    return subprocess.check_output([shutil.which(program) or program, *args])


def hazirla(w, d, ortak, arm=False, *, masa=False):
    # Başlangıç kodundan sonra sabit konum. BSS için yükleyici sıfırlı heap verir.
    taban, heap = 0x54200000 + 32, 0x54600000
    hedef = 'x86_64-unknown-none'
    parcalar = [*ortak[:5], 'runtime/mimari/x86_64/kullanici/ir_calisma.kem']
    mimari = 'x86_64-none'
    dis = GIRISLER
    ozel = ('ir_cikis', 'ir_sifir', 'ir_kaydir')
    if arm:
        hedef, mimari = 'aarch64-unknown-none', 'arm64'
    if arm and masa:
        # Dosya tabanlı EL0 ile Model B'nin yükleme adresleri ve çıkış ABI'leri ayrı.
        parcalar.append('tests/qemu/ir_masa_arm.kem')
    elif arm:
        taban, heap = 0x54000000 + 32, 0x54110000
        parcalar = [*ortak[:4], 'runtime/mimari/arm64/kullanici/ir_calisma.kem']
        dis += ('kdl_yazdir_tam', 'kdl_yazdir_tam64', 'kdl_yaz_tam', 'kdl_yaz_tam64', 'kdl_yazdir_satir')
    kesir = {'kdl_yazdir_kesirli': ('ir_kesir_yaz', 163),
             'kdl_kesirli_metin': ('kem_ondalik_bit_metin', 6663)}
    kokler = (*dis, *ozel) if arm else (*dis, 'ir_izle', 'ir_tani')
    kokler += ('ir_kesir_islem', *(ad for ad, _ in kesir.values()))
    kaynak = w / 'rt.kem'
    kaynak.write_bytes(b'\n'.join(Path(p).read_bytes() for p in parcalar))
    from surec_elf import IR_BAYRAKLARI, onbellek_acik
    from urun208 import anahtar, depo, ortak as ortak_urun

    def uret():
        return _paket(w, d, kaynak, mimari, hedef, taban, heap, kokler, dis, kesir, ozel, arm)

    if not onbellek_acik():
        return uret()
    # Son ELF'in anahtarı kurulmadan önce bu paket gerekir. C ve KEMGU
    # çalışma zamanı ile üretici kodun kendisini birlikte özetle.
    girdiler = (kaynak, Path(__file__), Path(__file__).with_name('surec_elf.py'),
                'test/strip_defined_declares.awk', 'test/kullanici/ir_kesir.c',
                'test/kullanici/kemgu_ondalik.c')
    ad = anahtar('ir', (d, 'awk', 'clang', 'ld.lld', 'llvm-objcopy', 'llvm-nm'), girdiler,
                 (mimari, hedef, taban, heap, masa, *IR_BAYRAKLARI, *kullanici_bayraklari(arm)))

    def yayinla(ara):
        (ara/'ek.kem').write_bytes(uret())
        for isim in ('rt.bin', 'paket.o'):
            shutil.copyfile(w/isim, ara/isim)

    yol = ortak_urun(depo(), ad, ('ek.kem', 'rt.bin', 'paket.o'), yayinla)
    for isim in ('rt.bin', 'paket.o'):
        shutil.copyfile(yol/isim, w/isim)
    return (yol/'ek.kem').read_bytes()


def _paket(w, d, kaynak, mimari, hedef, taban, heap, kokler, dis, kesir, ozel, arm):
    ham = w / 'rt.ham.ll'
    ham.write_bytes(calistir(d, '--llvm', '--mimari', mimari, kaynak))
    ir = w / 'rt.ll'
    ir.write_bytes(calistir('awk', '-f', 'test/strip_defined_declares.awk', ham))
    nesne, elf, veri = (w / ('rt.' + u) for u in ('o', 'elf', 'bin'))
    ir_nesne(ir, nesne, arm)
    # Sayısal paketin çağrı sınırı tamsayıdır.
    ek = []
    for ad in ('ir_kesir', 'kemgu_ondalik'):
        ek.append(w / (ad + '.o'))
        calistir('clang', '-target', hedef, '-ffreestanding', '-nostdlib', '-O2',
                 '-Wall', '-Wextra', '-Werror', '-ffunction-sections', '-fdata-sections',
                 *kullanici_bayraklari(arm), '-Dsis_cik=ir_cikis' if arm else '-mno-red-zone',
                 '-c', 'test/kullanici/' + ad + '.c', '-o', ek[-1])
    betik = w / 'rt.ld'
    betik.write_text(f'''ENTRY(ir_kur)
SECTIONS {{
    . = {taban};
    .kod : {{ *(.text .text.* .rodata .rodata.*) }}
    .data : {{ *(.data) }}
    ASSERT(SIZEOF(.data) == 0, "Ilk degerli veri desteklenmiyor")
    . = {heap};
    .bss (NOLOAD) : {{ *(.data.kem_yetki_sayac) *(.bss .bss.* COMMON) }}
    ASSERT(SIZEOF(.bss) <= 4096, "BSS sayfayi asti")
    .diger : {{ *(.data.*) }}
    ASSERT(SIZEOF(.diger) == 0, "Ek veri desteklenmiyor")
    /DISCARD/ : {{ *(.note* .comment .eh_frame*) }}
}}''', encoding='utf-8')
    calistir('ld.lld', '--gc-sections', '-T', betik, '-o', elf, nesne, *ek,
             *('--undefined=' + ad for ad in kokler))
    calistir('llvm-objcopy', '-O', 'binary', '-j', '.kod', elf, veri)
    boy = veri.stat().st_size
    assert 0 < boy < 65536
    adres = {ad: int(n, 16) - taban for n, _, ad in
             (s.split() for s in calistir('llvm-nm', '--defined-only', elf).decode().splitlines()
              if len(s.split()) == 3)}
    assert all(0 <= adres[ad] < boy for ad in (*kokler, 'ir_kur'))
    # Veri yolu derleme anahtarını etkilemesin. Baytların kendisi özete girer.
    asm = w / 'rt.S'
    asm.write_text(f'.section .rodata\n.global ir_paket\nir_paket:\n.incbin "{veri.resolve().as_posix()}"\n',
                   encoding='utf-8')
    calistir('clang', '-target', hedef, '-c', asm, '-o', w / 'veri.o')
    # Sabit çözümleme üreticide, işlemler ise üretilen programda çalışır.
    calistir('ld.lld', '-r', w / 'veri.o', *ek, '-o', w / 'paket.o')
    paket = 'leaq ir_paket(%rip), $0'
    if arm:
        paket = 'adrp $0, ir_paket\nadd $0, $0, :lo12:ir_paket'
    kod = [f'sabit IR_TABAN: tam64={taban-32};', f'sabit IR_KUR: tam64={adres["ir_kur"]};', f'sabit IR_BOY: tam64={boy};',
           'çıplak işlev ir_paket_adresi() -> tam64 {',
           '    değişken p: tam64=0;',
           '    güvensiz { satıriçi_asm { mimari: ' + ('arm64' if arm else 'x86_64')
           + ' şablon: r#"' + paket + '"# çıktı("=r",&p) } }',
           '    ver p;', '}',
           'işlev ir_dis(r: &değişken IrOkur) -> tam64 {']
    # İmzayı derleyicinin gerçekten ürettiği tanımdan al.
    metin = ir.read_text(encoding='utf-8')
    for ad in dis:
        donus, param = re.findall(r'^define (\w+) @' + ad + r'\(([^)]*)\)', metin, re.M)[0]
        imza = TUR[donus] + 1
        for arg in param.split(', ') if param else ():
            imza = imza * 100 + TUR[arg.split()[0]]
        kimlik = f'r.bolge={BOLGE[ad]}; ' if ad in BOLGE else ''
        kod.append(f'    eğer ir_al(r,"{ad}(") {{ {kimlik}r.imza={imza}; ver {adres[ad]}; }}')
    for ad, (hedef_ad, imza) in kesir.items():
        kod.append(f'    eğer ir_al(r,"{ad}(") {{ r.imza={imza}; ver {adres[hedef_ad]}; }}')
    kod.extend(('    ver -1;', '}'))
    for sabit, ad in [('IZ', 'ir_izle'), ('TANI', 'ir_tani')]:
        kod.append(f'sabit IR_{sabit}: tam64={0 if arm else adres[ad]};')
    kod.append(f'sabit IR_KESIR: tam64={adres["ir_kesir_islem"]};')
    # Elle yazılmış bağın geçici yazmaçları çağrı kuralına göre belirtilir.
    if arm:
        cagri, cikti, a, b = 'bl ir_sabit_bit', 'x0', 'x0', 'x1'
        gecici = [f'x{i}' for i in range(1, 19)] + ['x30']
    else:
        cagri, cikti, a, b = 'pushq %rbx\nmovq %rsp, %rbx\nandq $$-16, %rsp\ncall ir_sabit_bit\nmovq %rbx, %rsp\npopq %rbx', 'rax', 'rdi', 'rsi'
        gecici = ['rdi', 'rsi', 'rdx', 'rcx', 'r8', 'r9', 'r10', 'r11']
    # İçteki C çağrısı geçici SIMD yazmaçlarını da değiştirebilir.
    # AAPCS64 v8…v15'in yalnız alt yarısını korur.
    gecici += [f'v{i}' for i in range(32)] if arm else [f'xmm{i}' for i in range(16)]
    bozulan = ' '.join('bozulan("~{' + x + '}")' for x in [*gecici, 'memory', 'cc'])
    kod.extend(['çıplak işlev ir_sabit_oku(p: tam64,t: tam64) -> tam64 {',
                '    değişken v: tam64=0;',
                '    güvensiz { satıriçi_asm { mimari: ' + ('arm64' if arm else 'x86_64')
                + ' şablon: r#"' + cagri + '"# çıktı("={' + cikti + '}",&v) '
                + 'girdi("{' + a + '}",p) girdi("{' + b + '}",t) ' + bozulan + ' } }',
                '    ver v;', '}'])
    kod.append('sabit IR_ARM: mantıksal=' + ('doğru;' if arm else 'yanlış;'))
    for simge, ad in zip(('CIK', 'SIFIR', 'KAYDIR'), ozel):
        kod.append(f'sabit IR_{simge}: tam64={adres[ad] if arm else 0};')
    return ('\n' + '\n'.join(kod) + '\n').encode()
