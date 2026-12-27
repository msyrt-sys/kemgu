"""[D-1060] G110: kesmeyle geçiş yapan dil görevlerinde çekirdek ayırıcısı, genel bölge ve görev bölgesi.

Üretim çekirdeğinin Makefile'daki birleşik kaynağına `gorev_bellek_konuk.kem` eklenir, zamanlayıcı sıklaştırılır.
QEMU `-icount` ile koşar: kesme talimat sayısına bağlıdır, sonuç konak yükünden bağımsız ve yinelenebilirdir.
Her sabotaj TEK korumayı kaldırır ve kendi evresini kırmızıya çevirmelidir; çevirmiyorsa kapı ölçmüyordur.

  gorev_bellek_kahin.py [arm|x86 ...] [--sabotaj ad | --sabotajsiz] [--tur N] [--sakla dizin]
"""
import argparse
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import sys
from time import monotonic

from bekle import BeklemeAsimi, bekle, konuk_izle, qmp_baglan
from calisma_dizini import calisma_dizini
from dalga12_kahin import Qmp
from smp_kahin import bellek, sayac, semboller

KOK = Path(__file__).resolve().parents[2]
HEDEF = {
    'arm': ('kem_os_comb.kem', 'arm64', 'işlev main() -> tam32 {'),
    'x86': ('kem_os_x86_comb.kem', 'x86_64-none', 'işlev main() -> tam32 {'),
}
# Kesme aralığı (talimat ~ ns, icount shift=0). Asal: geçiş noktaları döngüyle eş adıma kilitlenmesin.
ARALIK_NS = 20011
EK = {
    'arm': 'çıplak işlev gb_kesme_kapat() -> tam64 { ver kak_irq_kapat(); }\n'
           'çıplak işlev gb_kesme_geri(f: tam64) { kak_irq_geri(f); }\n'
           'çıplak işlev gb_kesme_acik(f: tam64) -> tam64 { eğer (f & 128) == 0 { ver 1; } ver 0; }\n'
           'çıplak işlev gb_aralik() { kem_timer_aralik = kz_cntfrq() / %d; }\n'
           'çıplak işlev gb_heap_taban() -> tam64 { değişken x: tam64 = 0; güvensiz { satıriçi_asm { mimari: arm64'
           ' şablon: r#"adrp $0, __heap_start\nadd $0, $0, :lo12:__heap_start"# çıktı("=r", &x) } } ver x; }\n'
           % (10**9 // ARALIK_NS),
    'x86': 'çıplak işlev gb_kesme_kapat() -> tam64 { ver kilit_kesme_kapat(); }\n'
           'çıplak işlev gb_kesme_geri(f: tam64) { eğer (f & 512) != 0 { kz_irq_ac(); } değilse { kg_irq_kapat(); } }\n'
           'çıplak işlev gb_kesme_acik(f: tam64) -> tam64 { eğer (f & 512) != 0 { ver 1; } ver 0; }\n'
           'çıplak işlev gb_aralik() { kem_port_yaz8(67 olarak dtam16, 54 olarak dtam8);'
           ' kem_port_yaz8(64 olarak dtam16, %d olarak dtam8); kem_port_yaz8(64 olarak dtam16, 0 olarak dtam8); }\n'
           'çıplak işlev gb_heap_taban() -> tam64 { değişken x: tam64 = 0; güvensiz { satıriçi_asm { mimari: x86_64'
           ' şablon: r#"movq $$__heap_start, $0"# çıktı("=r", &x) } } ver x; }\n'
           % (1193182 * ARALIK_NS // 10**9),
}


ADET = {'GB_HEAP_TUR': 4, 'GB_HEAP_N': 2000, 'GB_METIN_N': 4000, 'GB_KANAL_N': 1500}
DONGU_N = 300
# Üretim kaynağında TEK korumayı kaldıran değişiklikler ve kırmızıya dönmesi gereken evre.
SABOTAJ = {
    # Ayırıcı girişindeki kesme maskesi (tek CPU yolu).
    'heap-arm': ('HEAP', [("        değişken eski: tam64 = kak_irq_kapat();\n        değişken tek: *tam8 = kem_heap_ayir(n);\n"
                           "        kak_irq_geri(eski);\n", "        değişken tek: *tam8 = kem_heap_ayir(n);\n"),
                          ("        değişken eski: tam64 = kak_irq_kapat();\n        kem_heap_iade(p);\n"
                           "        kak_irq_geri(eski);\n", "        kem_heap_iade(p);\n")]),
    'heap-x86': ('HEAP', [("smp_bellek_kilitleri==0 { ver kilit_kesme_kapat(); }", "smp_bellek_kilitleri==0 { ver -1; }"),
                          ("smp_bellek_kilitleri==0 { kilit_kesme_geri(f); }", "smp_bellek_kilitleri==0 { ver; }")]),
    # Çağıranın kesme durumunu geri yüklemek yerine körlemesine açmak.
    'geri-arm': ('HEAP', [("*tam8 = kem_heap_ayir(n);\n        kak_irq_geri(eski);", "*tam8 = kem_heap_ayir(n);\n        kak_irq_geri(0);"),
                          ("        kem_heap_iade(p);\n        kak_irq_geri(eski);", "        kem_heap_iade(p);\n        kak_irq_geri(0);")]),
    'geri-x86': ('HEAP', [("smp_bellek_kilitleri==0 { kilit_kesme_geri(f); }", "smp_bellek_kilitleri==0 { kz_irq_ac(); }")]),
    # Görev geçişinde genel bölgenin takası.
    'bolge': ('METIN', [("    kem_global_bolge = kg_oku64(b); ", "    ")]),
    # Büyümenin bölge sahibini sorması.
    'sahip': ('KANAL', [("eğer kem_bolge_benim(gv) {", "eğer gv != 0 {")]),
    # Görev geçişinde tahliye döngü durumunun takası.
    'dongu': ('DONGU', [("kem_tah_aktif_R = kg_oku64(b + 8);", ""),
                        ("    kem_tah_yigin_ust = kg_oku64(b + 16); kem_tah_son_yeni = kg_oku64(b + 24);\n", "")]),
}
TIK_ALT = 50
TIK_UST = 60000   # sağlıklı koşu en sık kesmede ~20 bin


def arac(ad):
    return shutil.which(ad) or ad


def kos(*komut, **ayar):
    s = subprocess.run([str(k) for k in komut], stdout=subprocess.PIPE, stderr=subprocess.PIPE, **ayar)
    if s.returncode:
        sys.exit(f'KIRMIZI: {komut[0]} rc={s.returncode}\n' + s.stderr.decode(errors='replace')[-3000:])
    return s.stdout


def cekirdek_kaynagi(ad):
    """Makefile'ın üretim çekirdeği için birleştirdiği dosyalar (tek kaynak)."""
    cikti, _, giris = HEDEF[ad]
    satir, = re.findall(r'cat (runtime/kem_heap\.kem .*) > \$\(BUILD\)/' + re.escape(cikti),
                        (KOK / 'Makefile').read_text(encoding='utf-8'))
    parca = satir.split()
    metin = ''.join((KOK / y).read_text(encoding='utf-8') for y in parca)
    if metin.count(giris) != 1:
        sys.exit(f'KIRMIZI: {ad} çekirdeğinde tek main bekleniyor')
    return metin.replace(giris, 'işlev gb_eski_main() -> tam32 {')


BASLANGIC = {'arm': ['build/bm_a64_start.o'],
             'x86': [f'build/bm_x86_{o}.o' for o in ('start', 'kesme', 'gorev', 'uart', 'yazdir', 'panik')]}


def kucult(w, ad):
    """Ulaşılmayan çekirdeği at (9 MB IR → 0,4 MB; clang 40 sn → 2 sn). Asm'den adla erişilen simgeler korunur;
    ölü işlevin asm'i de başkasını canlı tuttuğu için sabit noktaya kadar yinelenir."""
    ir = w / 'k.ll'
    # Tanımsızlar ve başlangıç nesnesindeki zayıf varsayılanlar (.kem'in güçlü tanımı onları ezer).
    dis = set(re.findall(r'\b[UWw] (\S+)', kos(arac('llvm-nm'), *BASLANGIC[ad]).decode()))
    while True:
        metin = ir.read_text(encoding='utf-8')
        tanim = set(re.findall(r'^(?:define [^@\n]*)?@([\w.$]+)(?:\(| = )', metin, re.M))
        asm = ' '.join(re.findall(r'asm sideeffect[^"]*"([^"]*)"', metin))
        koru = tanim & (dis | set(re.findall(r'[\w.$]+', asm)) | {'main', 'kem_tik', 'kem_bump', 'kem_bos',
                                                                               'memcpy', 'memmove', 'memset'})   # LLVM sonradan üretir
        ir.write_bytes(kos(arac('opt'), '-S', '-passes=internalize,globaldce',
                           '-internalize-public-api-list=' + ','.join(sorted(koru)), ir))
        if ir.stat().st_size >= len(metin.encode()):
            return


def derle(w, ad, *, sabotaj=None, tahliye=False, derleyici='build/codegen', konuk='gorev_bellek_konuk.kem',
          baslangic=None, duzenle=None):
    """Birleşik kaynağı kur, üretimdeki heap bağını uygula, derle ve bağla."""
    nesneler = BASLANGIC[ad] if baslangic is None else baslangic
    kaynak = cekirdek_kaynagi(ad)
    if tahliye and 'küresel değişken kem_tahliye_sayisi' not in kaynak:   # [D-1070] ARM birleşik biriminde zaten var
        kaynak += (KOK / 'runtime/kem_tahliye.kem').read_text(encoding='utf-8')
    kaynak += EK[ad]
    kaynak += 'çıplak işlev gb_esik() { %s }\n' % ('kem_tahliye_esik_ayarla(0);' if tahliye else '')
    for sabit, deger in {**ADET, 'GB_DONGU_N': DONGU_N if tahliye else 0}.items():
        kaynak += f'sabit {sabit}: tam64 = {deger};\n'
    kaynak += (KOK / 'tests/qemu' / konuk).read_text(encoding='utf-8')
    if duzenle:
        kaynak = duzenle(kaynak)
    comb = w / 'comb.kem'
    comb.write_text(kaynak, encoding='utf-8')
    kos(sys.executable, KOK / 'test/x86_heap_bagla.py', *(['--arm'] if ad == 'arm' else []), comb)
    if sabotaj:
        metin = comb.read_text(encoding='utf-8')
        for eski, yeni in SABOTAJ[sabotaj][1]:
            if metin.count(eski) != 1:
                sys.exit(f'KIRMIZI: {sabotaj} sabotajı uygulanamadı ({metin.count(eski)} eşleşme): {eski!r}')
            metin = metin.replace(eski, yeni)
        comb.write_text(metin, encoding='utf-8')
    ham = kos(derleyici, '--llvm', *(['--tahliye'] if tahliye else []), '--mimari', HEDEF[ad][1], comb)
    (w / 'ham.ll').write_bytes(ham)
    (w / 'k.ll').write_bytes(kos(arac('awk'), '-f', KOK / 'test/strip_defined_declares.awk', w / 'ham.ll'))
    kucult(w, ad)
    # LLVM `malloc` + `memset`i `calloc`a çevirir; çekirdekte `calloc` yok. IR girdisinde -fno-builtin etkisiz.
    metin, n = re.subn(r'^(define .*\)(?: #\d+)?) \{$', r'\1 "no-builtin-calloc" {', (w / 'k.ll').read_text(encoding='utf-8'), flags=re.M)
    assert n, 'özniteliği taşıyacak tanım yok'
    (w / 'k.ll').write_text(metin, encoding='utf-8')
    elf = w / 'k.elf'
    if ad == 'arm':
        kos(arac('clang'), '-target', 'aarch64-unknown-none', '-ffreestanding', '-nostdlib', '-O2',
            '-Wno-override-module', '-ffunction-sections', '-fdata-sections', '-x', 'ir', w / 'k.ll', '-c', '-o', w / 'k.o')
        kos(arac('ld.lld'), '-m', 'aarch64linux', '-T', 'linker/bare-metal-aarch64.ld',
            '--defsym=__kem_yukleme_tabani=0x40080000', '--gc-sections', '-o', elf, w / 'k.o', *nesneler)
        kos(arac('llvm-objcopy'), '-O', 'binary', elf, w / 'k.img')
        return w / 'k.img'
    kos(arac('clang'), '-target', 'x86_64-unknown-none', '-ffreestanding', '-nostdlib', '-mgeneral-regs-only', '-O2',
        '-Wno-override-module', '-x', 'ir', w / 'k.ll', '-c', '-o', w / 'k.o')
    kos(arac('ld.lld'), '-m', 'elf_x86_64', '-T', 'linker/bare-metal-x86_64.ld', '-o', elf, w / 'k.o',
        *nesneler)
    return elf


def liste_tanisi(q, w, sim):
    """Kilitlenen konuğun serbest listesini konaktan yürü: döngü, aralık dışı blok ya da bozuk başlık."""
    taban, bump, h = sim['__heap_start'], sayac(q, w, sim['kem_bump']), sayac(q, w, sim['kem_bos'])
    ram = bellek(q, w, taban, bump - taban)
    sira = {}
    while h:
        if h in sira:
            return f'serbest liste DÖNGÜLÜ: {h:#x} hem {sira[h]}. hem {len(sira)}. sırada'
        if not taban <= h < bump or h % 16:
            return f'serbest listede yığın dışı blok {h:#x} ({len(sira)}. sıra)'
        sira[h] = len(sira)
        boy, sonraki = struct.unpack_from('<qQ', ram, h - taban)
        if boy < 32 or boy % 16 or h + boy > bump:
            return f'serbest blok {h:#x} başlığı bozuk: boy={boy:#x}'
        h = sonraki
    return f'serbest liste biçimli ({len(sira)} blok)'


def calistir(w, ad, imaj, *, shift=0, sure=240, tik_ust=TIK_UST):
    """shift: icount ölçeği; None → KVM. Kilitlenme duvar saatiyle değil konuğun kesme sayacıyla anlaşılır."""
    sim = semboller(w / 'k.elf')
    seri = w / 'seri'
    seri.write_bytes(b'')
    soket = w / 'qmp'
    soket.unlink(missing_ok=True)
    if ad == 'arm':
        komut = ['qemu-system-aarch64', '-M', f'virt,gic-version={3 if shift is None else 2}']
        komut += ['-accel', 'kvm', '-cpu', 'host'] if shift is None else ['-accel', 'tcg', '-cpu', 'cortex-a72']
    else:
        komut = ['qemu-system-x86_64', '-M', 'q35', '-m', '256M', '-vga', 'std', '-no-reboot']
    if shift is not None:
        komut += ['-icount', f'shift={shift},sleep=off']
    komut += ['-display', 'none', '-monitor', 'none', '-nic', 'none', '-serial', f'file:{seri}',
              '-qmp', f'unix:{os.path.relpath(soket)},server=on,wait=off', '-kernel', str(imaj)]
    bas, tani = monotonic(), ''
    with (w / 'qemu.log').open('wb') as log, subprocess.Popen(komut, stdin=subprocess.DEVNULL, stdout=log, stderr=log) as p:
        try:
            with qmp_baglan(Path(os.path.relpath(soket)), p) as s, s.makefile('rwb', buffering=0) as f:
                q = Qmp(f, f)
                konuk_izle(p, q.call, seri)

                def durum():
                    cikti = seri.read_bytes()
                    return cikti, sayac(q, w, sim['kem_tik'])

                def bitti(v):
                    return re.search(rb'GB SON\n|ISTISNA|PANIK', v[0]) or v[1] > tik_ust

                try:
                    cikti, tik = bekle('görev kesmeleri', durum, bitti, sure=min(30, sure) if sure <= 90 else sure,
                                       aralik=.05, surec=p, ilerleme=(lambda v: (v[1], len(v[0]))) if sure <= 90 else None)
                    if b'GB SON\n' not in cikti:
                        tani = 'çekirdek durdu; ' if re.search(rb'ISTISNA|PANIK', cikti) else f'{tik_ust} kesmede bitmedi; '
                except BeklemeAsimi as hata:
                    tani = f'{hata}; '
                if tani:
                    q.call('stop')
                    tani += liste_tanisi(q, w, sim)
        finally:
            p.kill()
    return seri.read_text(encoding='utf-8', errors='replace').replace('\r', ''), tani, monotonic() - bas


def kusurlar(metin, tahliye):
    """(kırmızı evreler, kesmesi az evreler). Bitmeyen koşumda ulaşılamayan evreler de kırmızıdır."""
    e = {ad: {k: int(v) for k, v in re.findall(r'(\w+)=(-?\d+)', satir)}
         for ad, satir in re.findall(r'^GB (HEAP|METIN|KANAL|DONGU) (.*)$', metin, re.M)}
    kotu = [ad for ad in ['HEAP', 'METIN', 'KANAL'] + ['DONGU'] * tahliye
            if ad not in e or any(e[ad].get(k) for k in ('hata', 'bozuk', 'kayip'))]
    # Görevler gerçekten kesilerek iç içe koşmadıysa sıfır hata hiçbir şey göstermez.
    return kotu, [ad for ad in e if e[ad]['tik'] < TIK_ALT]


KESME_KOKLERI = {'arm': ('kdl_irq_isle',),
                 'x86': ('kdl_irq_isle', 'kdl_kesme_isle', 'kdl_apic_pit_irq', 'kdl_apic_timer_irq', 'kdl_ps2_irq')}
AYIRICI = {'malloc', 'free', 'smp_heap_ayir', 'smp_heap_iade', 'kem_heap_ayir', 'kem_heap_iade', 'kdl_bolge_ayir'}


def kesme_yolu(ir, ad):
    """Kesme işleyicisi ayırıcıya hiç girmemeli: girseydi kesilen görevin bölgesinden ayırırdı."""
    islev = dict(re.findall(r'^define [^@\n]*@"?([\w.$]+)"?\([^\n]*\{\n(.*?)^\}', ir, re.M | re.S))
    bekleyen, gorulen = [k for k in KESME_KOKLERI[ad] if k in islev], set()
    if 'kdl_irq_isle' not in bekleyen:
        sys.exit(f'KIRMIZI: {ad} kesme girişi IR\'da yok')
    while bekleyen:
        i = bekleyen.pop()
        if i in gorulen:
            continue
        gorulen.add(i)
        if i in AYIRICI:
            sys.exit(f'KIRMIZI: {ad} kesme işleyicisinden {i} çağrılıyor')
        bekleyen += [c for c in re.findall(r'\bcall [^@\n]*@"?([\w.$]+)"?\(', islev.get(i, '')) if c in islev or c in AYIRICI]
    print(f'  {ad}: kesme yolunda {len(gorulen)} işlev, ayırıcı çağrısı 0')


def kvm_var():
    return platform.machine() == 'aarch64' and os.access('/dev/kvm', os.R_OK | os.W_OK)


def olc(ad, *, tahliye, sabotaj, tur, sakla=None):
    """Bir derleme, birkaç kesme sıklığı. Döner: koşum başına kırmızı evreler."""
    sonuc = []
    with calisma_dizini(prefix='gorev-bellek-') as td:
        w = Path(td)
        imaj = derle(w, ad, sabotaj=sabotaj, tahliye=tahliye)
        if not sabotaj:
            kesme_yolu((w / 'ham.ll').read_text(encoding='utf-8'), ad)
        hizlar = list(range(tur)) + ([None] if ad == 'arm' and kvm_var() else [])
        for shift in hizlar:
            metin, tani, sure = calistir(w, ad, imaj, shift=shift)
            kotu, az = kusurlar(metin, tahliye)
            etiket = f"{ad} {'tahliye' if tahliye else 'düz'} {'kvm' if shift is None else f'{ARALIK_NS >> shift} talimat'}"
            satir = ' · '.join(s[3:] for s in metin.splitlines() if re.match('GB (HEAP|METIN|KANAL|DONGU)', s))
            print(f"  [{etiket}] {'KIRMIZI ' + ','.join(kotu) if kotu else 'temiz'} {sure:.1f} sn · {satir} {tani}", flush=True)
            # KVM'de kesme konağın zamanlamasına bağlıdır: iç içe geçme alt sınırı yalnız icount'ta aranır.
            if az and not kotu and shift is not None:
                sys.exit(f'KIRMIZI: {etiket}: {az} evresinde {TIK_ALT} kesme bile yok, ölçüm ayırt edici değil')
            sonuc.append(kotu)
            if sakla:
                shutil.copytree(w, sakla, dirs_exist_ok=True, ignore=shutil.ignore_patterns('qmp'))
    return sonuc


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('mimari', nargs='*', default=[])
    a.add_argument('--sabotaj', choices=SABOTAJ)
    a.add_argument('--sabotajsiz', action='store_true')
    a.add_argument('--tur', type=int, default=3)
    a.add_argument('--sakla', type=Path)
    v = a.parse_args()
    kotu = 0
    for ad in v.mimari or list(HEDEF):
        qemu = {'arm': 'qemu-system-aarch64', 'x86': 'qemu-system-x86_64'}[ad]
        if not shutil.which(qemu):
            print(f'ATLANDI ({qemu} yok): görev belleği {ad}')
            continue
        if not v.sabotaj:
            for tahliye in (False, True):
                kotu += sum(map(bool, olc(ad, tahliye=tahliye, sabotaj=None, tur=v.tur, sakla=v.sakla)))
        for sab, (evre, _) in SABOTAJ.items():
            if v.sabotajsiz or (v.sabotaj and sab != v.sabotaj) or sab.endswith(tuple('-' + m for m in HEDEF)) and not sab.endswith('-' + ad):
                continue
            s = olc(ad, tahliye=evre == 'DONGU', sabotaj=sab, tur=v.tur, sakla=v.sakla)
            tuttu = sum(evre in k for k in s)
            print(f'  {ad} sabotaj {sab}: {evre} evresi {tuttu}/{len(s)} koşuda kırmızı', flush=True)
            # Her sıklıkta yakalanması beklenir; KVM koşusu (varsa) yalnız bilgi.
            kotu += sum(evre not in k for k in s[:v.tur])
    if kotu:
        sys.exit(f'=== görev belleği: BAŞARISIZ ({kotu}) ===')
    print('=== görev belleği: geçti ===')


if __name__ == '__main__':
    main()
