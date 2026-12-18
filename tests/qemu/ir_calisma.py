"""Kullanıcı çalışma zamanını ir.elf içine bağla. Konukta yalnız izinli simgeler çözülür."""
from pathlib import Path
import re
import shutil
import subprocess

# Yalnız bu girişler bağlayıcının kökü ve konuk çağrı hedefi olabilir.
BOLGE = {'kdl_bolge_olustur': 1, 'kdl_global_bolge_al': 2,
         'kdl_bolge_serbest': 3, 'kdl_bolge_ayir': 4}
GIRISLER = (
    'kdl_metin_uzunluk', 'kdl_metin_bayt', 'kdl_metin_esit', 'kdl_metin_kes',
    'kdl_metin_birlestir', 'kdl_tam_metin', 'kdl_kod_metin',
    'kdl_yazdir_metin', 'kdl_yazdir_hata',
    *BOLGE,
    'kdl_dizi_olustur', 'kdl_dizi_boyut', 'kdl_dizi_kapasite_ayarla',
    *(f'kdl_dizi_{islem}_{tur}' for tur in ('tam', 'tam64', 'ptr', 'yapi')
      for islem in ('ekle', 'al', 'yaz')),
)
TUR = {'ptr': 65, 'void': 0, **{f'i{n}': n for n in (1, 8, 16, 32, 64)}}


def calistir(program, *args):
    return subprocess.check_output([shutil.which(program) or program, *args])


def hazirla(w, d, ortak):
    # Başlangıç kodundan sonra sabit konum. BSS için yükleyici sıfırlı heap verir.
    taban, heap = 0x54200000 + 32, 0x54600000
    hedef = 'x86_64-unknown-none'
    kaynak = w / 'rt.kem'
    parcalar = [*ortak[:4], 'runtime/mimari/x86_64/kullanici/ir_calisma.kem']
    kaynak.write_bytes(b'\n'.join(Path(p).read_bytes() for p in parcalar))
    ham = w / 'rt.ham.ll'
    ham.write_bytes(calistir(d, '--llvm', '--mimari', 'x86_64-none', kaynak))
    ir = w / 'rt.ll'
    ir.write_bytes(calistir('awk', '-f', 'test/strip_defined_declares.awk', ham))
    nesne, elf, veri = (w / ('rt.' + u) for u in ('o', 'elf', 'bin'))
    calistir('clang', '-target', hedef, '-ffreestanding', '-nostdlib', '-O2',
             '-mgeneral-regs-only', '-Wno-override-module', '-ffunction-sections',
             '-fdata-sections', '-c', ir, '-o', nesne)
    betik = w / 'rt.ld'
    betik.write_text(f'''ENTRY(ir_kur)
SECTIONS {{
    . = {taban};
    .kod : {{ *(.text .text.* .rodata .rodata.*) }}
    .data : {{ *(.data .data.*) }}
    ASSERT(SIZEOF(.data) == 0, "Ilk degerli veri desteklenmiyor")
    . = {heap};
    .bss (NOLOAD) : {{ *(.bss .bss.* COMMON) }}
    ASSERT(SIZEOF(.bss) <= 4096, "BSS sayfayi asti")
    /DISCARD/ : {{ *(.note* .comment .eh_frame*) }}
}}''', encoding='utf-8')
    calistir('ld.lld', '--gc-sections', '-T', betik, '-o', elf, nesne,
             *('--undefined=' + ad for ad in GIRISLER))
    calistir('llvm-objcopy', '-O', 'binary', '-j', '.kod', elf, veri)
    boy = veri.stat().st_size
    assert 0 < boy < 65536
    adres = {ad: int(n, 16) - taban for n, _, ad in
             (s.split() for s in calistir('llvm-nm', '--defined-only', elf).decode().splitlines()
              if len(s.split()) == 3)}
    assert all(0 <= adres[ad] < boy for ad in (*GIRISLER, 'ir_kur'))
    # Veri yolu derleme anahtarını etkilemesin. Baytların kendisi özete girer.
    asm = w / 'rt.S'
    asm.write_text(f'.section .rodata\n.global ir_paket\nir_paket:\n.incbin "{veri.resolve().as_posix()}"\n',
                   encoding='utf-8')
    calistir('clang', '-target', hedef, '-c', asm, '-o', w / 'paket.o')
    kod = [f'sabit IR_KUR: tam64={adres["ir_kur"]};', f'sabit IR_BOY: tam64={boy};',
           'çıplak işlev ir_paket_adresi() -> tam64 {',
           '    değişken p: tam64=0;',
           '    güvensiz { satıriçi_asm { mimari: x86_64 şablon: r#"leaq ir_paket(%rip), $0"# çıktı("=r",&p) } }',
           '    ver p;', '}',
           'işlev ir_dis(r: &değişken IrOkur) -> tam64 {']
    # İmzayı derleyicinin gerçekten ürettiği tanımdan al.
    metin = ir.read_text(encoding='utf-8')
    for ad in GIRISLER:
        donus, param = re.findall(r'^define (\w+) @' + ad + r'\(([^)]*)\)', metin, re.M)[0]
        imza = TUR[donus] + 1
        for arg in param.split(', ') if param else ():
            imza = imza * 100 + TUR[arg.split()[0]]
        kimlik = f'r.bolge={BOLGE[ad]}; ' if ad in BOLGE else ''
        kod.append(f'    eğer ir_al(r,"{ad}(") {{ {kimlik}r.imza={imza}; ver {adres[ad]}; }}')
    kod.extend(('    ver -1;', '}'))
    return ('\n' + '\n'.join(kod) + '\n').encode()
