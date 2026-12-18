"""Üretecin denetim akışını ve retlerini gerçek x86 konuğunda sına."""
from pathlib import Path
import re
import subprocess
import sys

from acilis_kaydi import icerik
from boru_kahin import BoruConsole
from dalga12_fat import Fat
from dalga12_kahin import boot
from surec_elf import derle
from surec_imaj import imajlar


def llvm(yol):
    return subprocess.check_output(['build/codegen', '--llvm', '--mimari', 'x86_64-none', yol])


def hedef_retleri(ir, yerel, yabanci):
    ilk, kalan = ir.split(b'\n', 1)
    assert ilk == b'target triple = "' + yerel + b'-unknown-none-elf"'
    gecersiz = b'ir_elf: gecersiz target triple\n'
    uyusmaz = b'ir_elf: target triple konuk mimarisiyle uyusmuyor\n'
    return {
        'ters': (ir.replace(yerel, yabanci, 1), uyusmaz),
        'bilinmez': (ir.replace(yerel, b'riscv64', 1), gecersiz),
        'eksik': (kalan, gecersiz),
        'onek': (ir.replace(b'-elf"', b'-elf-ek"', 1), gecersiz),
    }


def simge_siniri(hedef):
    # İlk ve son simgenin adresleri ayrı çözülmeli. main tabloyu tüketmez.
    ek = b' noredzone' if hedef == b'x86_64' else b''
    bas = b'target triple = "' + hedef + b'-unknown-none-elf"\n'

    def yardimci(i):
        deger = 11 if i == 0 else 31 if i == 319 else 0
        return (b'define i32 @f%d(ptr %%rho)' % i + ek
                + b' {\nentry:\n  ret i32 %d\n}\n' % deger)

    tam = bas + b''.join(yardimci(i) for i in range(320))
    tam += (b'define i32 @main()' + ek + b' {\nentry:\n  %0 = call i32 @f0(ptr null)\n'
            b'  %1 = call i32 @f319(ptr null)\n  %2 = add i32 %0, %1\n  ret i32 %2\n}\n')
    son = yardimci(320)
    tani = b'ir_elf: desteklenmeyen IR\n%d\n%s\n' % (
        len(tam) + len(b'define i32 @'), son.splitlines()[0])
    return tam, tam + son, tani


def genis_yapi(hedef, n):
    govde = b'target triple = "' + hedef + b'-unknown-none-elf"\n'
    govde += b'%Y = type { ' + b', '.join([b'i64'] * n) + b' }\n'
    govde += b'define i32 @main()' + (b' noredzone' if hedef == b'x86_64' else b'')
    return govde + b' {\nentry:\n  %0 = alloca %Y\n  ret i32 42\n}\n'


def olumsuzlar(hedef):
    yield 'alan65', genis_yapi(hedef, 65)
    # Hatalı komutun ardından geçerli dönüş bulunur. Çevirici hatayı
    # atlayıp yürütülebilir bir dosya üretirse bu da başarısızlıktır.
    bas = b'target triple = "' + hedef + b'-unknown-none-elf"\n'
    bas += b'define i32 @main()' + (b' noredzone' if hedef == b'x86_64' else b'')
    bas += b' {\nentry:\n  '
    for ad, komut in {
        'fptur': 'fadd i32 21, 21',
        'fpkars': 'fcmp ueq double 1.0, 0.0',
        'fpcikti': 'call void @kdl_yazdir_kesirli(float 1.0)',
        'fptasi': 'fptosi double 1.0 to i8',
        'fpdon': 'sitofp i64 42 to i64',
        'fpyapi': 'alloca {float, half}',
        'fpuzun': 'fadd double 1.' + '0' * 127 + ', 2.0',
        'ham': 'inttoptr i64 1 to ptr',
        'kapbos': 'insertvalue { ptr, ptr } undef, ptr null, 0',
        'kapyok': 'call i32 %88()',
        'kanal': 'call ptr @kdl_kanal_olustur(i64 4)',
        'kbit': 'xor float 2.0, 1.0',
        'yeteksik': 'alloca %kdl_yetki',
        'yetdon': 'call i32 @kdl_yetki_geri_al(ptr null)',
    }.items():
        satir = ('' if komut.startswith('call void') else '%0 = ') + komut
        yield ad, bas + satir.encode() + b'\n  ret i32 42\n}\n'


def kos(w, d):
    derle(d, Path('test/kullanici/parcalar/ir_elf.kem'), w / 'ir.elf')
    dosya = {}
    denemeler = {'cg5_gcd': 42, 'cg5_fib': 55, 'cg6_i64param': 42, 'cg1_bolme': 42}
    for ad in denemeler:
        dosya[ad + '.ll'] = llvm(Path('test/cg_korpus', ad + '.kem'))
    dosya['alan64.ll'] = genis_yapi(b'x86_64', 64)
    denemeler['alan64'] = 42
    # Aynı kenarda iki phi. Yinelemede değerler eşzamanlı yer değiştirmeli.
    ilk = dosya['cg5_fib.ll'].split(b'define ')[0]
    dosya['phi.ll'] = ilk + b'''define i32 @main() noredzone {
entry:
  br label %bb0
bb0:
  %0 = phi i32 [ 6, %entry ], [ %1, %bb1 ]
  %1 = phi i32 [ 7, %entry ], [ %0, %bb1 ]
  %2 = icmp eq i32 %0, 6
  br i1 %2, label %bb1, label %bb2
bb1:
  br label %bb0
bb2:
  %3 = mul i32 %0, %1
  ret i32 %3
}
'''
    denemeler['phi'] = 42
    dosya['bos.ll'] = dosya['cg1_bolme.ll'].replace(b'84, 2', b'84, 0')
    denemeler['bos'] = 134
    yaz = w / 'yaz.kem'
    yaz.write_text('işlev main() -> tam32 { yazdir_metin("ölçüm"); yazdir_tam(-23); '
                   'yaz_tam(0); yazdir_satir(); yazdir_tam64(5 olarak tam64); ver 42; }', encoding='utf-8')
    dosya['yaz.ll'] = llvm(yaz)
    denemeler['yaz'] = 42
    dosya['yok.ll'] = dosya['phi.ll'].replace(b'label %bb2', b'label %bb9')
    dosya['tip.ll'] = dosya['cg6_i64param.ll'].replace(b'load i64', b'load i32')
    # void(i32) ile i32() aynı imzaya indirgenmemeli.
    dosya['imza.ll'] = ilk + b"""define void @is(ptr %rho, i32 %a0) noredzone {
entry:
  ret void
}
define i32 @main() noredzone {
entry:
  %0 = call ptr @kdl_global_bolge_al()
  %1 = call i32 @is(ptr %0)
  ret i32 %1
}
"""
    dosya['dogru.ll'] = dosya['imza.ll'].replace(
        b'%1 = call i32 @is(ptr %0)\n  ret i32 %1',
        b'call void @is(ptr %0, i32 3)\n  ret i32 42')
    denemeler['dogru'] = 42
    for ad, ifade in {
        'sabit': b'ret i32 42',
        'kesir': b'call void @kdl_yazdir_kesirli(double 1.2345678901234567)\n'
                 b'  call void @kdl_yazdir_kesirli(double 9.9999999e-06)\n'
                 b'  %0 = uitofp i32 42 to float\n  %1 = fpext float %0 to double\n'
                 b'  %2 = fptoui double %1 to i32\n  ret i32 %2',
        'katbit': b'%0 = xor i32 63, 21\n  ret i32 %0',
        'katve': b'%0 = and i32 43, 62\n  ret i32 %0',
        'katveya': b'%0 = or i32 40, 2\n  ret i32 %0',
        'katla': b'%0 = mul i32 -6, -7\n  ret i32 %0',
        # İkinci kullanım varsa tek kullanımlık RAX yolu seçilmemeli.
        'cift': b'%0 = add i32 20, 1\n  %1 = add i32 %0, %0\n  ret i32 %1',
        'olu': b'%0 = add i32 1, 5\n  ret i32 42',
        'tasma': b'%0 = add i32 2147483647, 1\n  %1 = icmp slt i32 %0, 0\n'
                 b'  %2 = zext i1 %1 to i32\n  %3 = add i32 %2, 41\n  ret i32 %3',
        'panik': b'%0 = srem i32 5, 0\n  ret i32 42',
    }.items():
        dosya[ad + '.ll'] = ilk + b'define i32 @main() noredzone {\nentry:\n  ' + ifade + b'\n}\n'
        denemeler[ad] = 134 if ad == 'panik' else 42
    nokta = llvm(Path('test/cg_korpus/cg7b_nokta.kem'))
    sec = llvm(Path('test/cg_korpus/cg_secimlik.kem'))
    dizi = llvm(Path('test/cg_korpus/cg8_temel.kem'))
    metin = llvm(Path('test/cg_korpus/cg7a_uzunluk.kem'))
    kap = llvm(Path('test/cg_korpus/cg_kapanis_temel.kem'))
    yetki = llvm(Path('test/cg_korpus/cg_yetki.kem'))
    kanal = llvm(Path('test/cg_korpus/cg_kanal_temel.kem'))
    bozuk = {
        'yetyuva': (yetki, b'@kdl_yetki_olustur(ptr %5', b'@kdl_yetki_olustur(ptr %1'),
        'yetalan': (yetki, b'i16, i8, [3 x i8]', b'i16, i8, [8 x i8]'),
        'yetiptal': (yetki, b'@kdl_yetki_geri_al(ptr %0)', b'@kdl_yetki_geri_al(ptr null)'),
        'kanalbos': (kanal, b'@kdl_kanal_gonder(ptr %4,', b'@kdl_kanal_gonder(ptr null,'),
        'kanaltip': (kanal, b'@kdl_kanal_al(ptr %10)', b'@kdl_kanal_al(ptr %2)'),
        'bitdar': (dosya['katla.ll'], b'mul i32', b'and i24'),
        'kapboy': (llvm(Path('test/cg_korpus/cg_kapanis_dizi.kem')),
                   b'@malloc(i64 ptrtoint (ptr getelementptr ({ i32 }, ptr null, i32 1) to i64))',
                   b'@malloc(i64 1)'),
        'kapad': (kap, b'ptr @lambda_0, 0', b'ptr @olmayan, 0'),
        'kapalan': (kap, b'ptr @lambda_0, 0', b'ptr @lambda_0, 2'),
        'kaphedef': (kap, b'call i32 %17(', b'call i32 %18('),
        'kapsahte': (kap, b'inttoptr (i64 1 to ptr)', b'inttoptr (i64 2 to ptr)'),
        'kapcevre': (kap, b'ptr %env, i32 0, i32 0', b'ptr %env, i32 0, i32 1'),
        'fpbol': (dosya['kesir.ll'], b'fpext float', b'fpext double'),
        'fptip': (dosya['kesir.ll'], b'fptoui double', b'fptoui i64'),
        'fpus': (dosya['kesir.ll'], b'9.9999999e-06', b'9.9999999e-'),
        'fpbit': (dosya['kesir.ll'], b'fpext float', b'bitcast float'),
        'alan': (nokta, b', i32 0, i32 1', b', i32 0, i32 2'),
        'etiket': (sec, b'{i8, i32}', b'{i8, float}'),
        'dizitur': (dizi, b'call i32 @kdl_dizi_al_tam(', b'call i32 @kdl_dizi_al_tam64('),
        'uzunluk': (metin, b'call i32 @kdl_metin_uzunluk(', b'call i64 @kdl_metin_uzunluk('),
        'dizgi': (metin, b'merhaba\\00', b'merhaba!!'),
    }
    for ad, (ir, eski, yeni) in bozuk.items():
        assert eski in ir, ad
        dosya[ad + '.ll'] = ir.replace(eski, yeni, 1)
    ek = dict(olumsuzlar(b'x86_64'))
    for ad, veri in ek.items():
        assert ad + '.ll' not in dosya
        dosya[ad + '.ll'] = veri
    hedef = hedef_retleri(dosya['sabit.ll'], b'x86_64', b'aarch64')
    for ad, (girdi, _) in hedef.items():
        dosya[ad + '.ll'] = girdi
    usb, nvme, sata = imajlar(w, {'ir.elf': (w / 'ir.elf').read_bytes()}, dosyalar=dosya)
    with boot(w, usb[0], nvme, sata, klavye='ps2', ag_aygitlari=('-nic', 'none')) as (q, p, ser):
        c = BoruConsole(w, q, p, ser)
        for ad, kod in denemeler.items():
            def cevir(ham):
                assert re.fullmatch(rb'ELF bayt, heap, tik\n(\d+\n){3}\[ir.elf pid=\d+ cikis=0\]\n', ham), (ad, ham)
            def sonuc(ham):
                on = b'PANIK: sifira bolme\n' if ad in ('bos', 'panik') else b''
                if ad == 'kesir':
                    on = re.escape(b'1.23457\n1e-05\n')
                if ad == 'yaz':
                    on = 'ölçüm\n-23\n0\n5\n'.encode()
                assert re.fullmatch(on + fr'\[{ad}.elf pid=\d+ cikis={kod}\]\n'.encode(), ham), (ad, kod, ham)
            c.run(f'calistir /ev/bin/ir.elf /ev/veri/{ad}.ll /ev/{ad}.elf', cevir)
            c.run(f'calistir /ev/{ad}.elf', sonuc)
        retler = ('yok', 'tip', 'imza', *bozuk, *ek)
        for ad in retler:
            def red(ham):
                m = re.fullmatch(rb'ir_elf: desteklenmeyen IR\n(\d+)\n([^\n]+)\n'
                                 rb'\[ir\.elf pid=\d+ cikis=1\]\n', ham)
                ir = dosya[ad + '.ll']
                assert m and int(m[1]) <= len(ir) and m[2] in ir, (ad, ham)
            c.run(f'calistir /ev/bin/ir.elf /ev/veri/{ad}.ll /ev/{ad}.bad', red)
        for ad, (_, tani) in hedef.items():
            def mimari_red(ham):
                assert re.fullmatch(re.escape(tani) + rb'\[ir.elf pid=\d+ cikis=1\]\n', ham), ham
            c.run(f'calistir /ev/bin/ir.elf /ev/veri/{ad}.ll /ev/red.elf', mimari_red)
        c.shutdown()
    fat = Fat(usb[1].read())
    adlar = {s.lower() for s in fat.directory(fat.root)}
    assert 'red.elf' not in adlar
    assert not adlar.intersection(ad + '.bad' for ad in retler)
    # Katlanmış değer için yalnız yuvaya yazma ve geri okuma eklenir.
    boy = {ad: len(icerik(fat, ad + '.elf')) for ad in ('sabit', 'katla', 'olu', 'katbit', 'katve', 'katveya')}
    assert boy['katla'] == boy['sabit'] + 14, boy
    assert all(boy[ad] == boy['katla'] for ad in ('katbit', 'katve', 'katveya')), boy
    assert boy['olu'] == boy['sabit'], boy
    print('DALGA55 IR OK', d, len(denemeler), 'çalıştırma,', len(retler) + len(hedef), 'ret')


if __name__ == '__main__':
    kos(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
