"""[D-1810] Çekirdeğin sınır ve zaman denetimleri: üretim kaynağı + konuk, iki mimaride.

Konuk, üretim işlevlerini doğrudan çağırır ve her sonucu basar. Beklenen değerler burada elle yazılıdır.
Her bozma TEK onarımı eski hâline getirir ve adı verilen satırı kırmızıya çevirmelidir.

  cekirdek_sinir_kahin.py arm|x86 [--bozma ad | --bozmasiz] [--derleyici yol]
"""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import sys

import gorev_bellek_kahin as gb
from bekle import BeklemeAsimi, bekle
from calisma_dizini import calisma_dizini

SON = b'CS SON\n'
GIRIS = 0x54000000
OLAGAN = [
    ('yaz511', 511), ('yaz512', -1), ('yaz4000', -1), ('oku511', 511), ('ilk', 98), ('sonbayt', 98), ('bitis', 0),
    ('nobet', 0), ('tampon511', -1), ('mfs512', 0), ('mfs512oku', 512), ('sys512', -1), ('mfs513', -4),
    ('mfseksi', -4), ('mfskaldi', 512),
    ('bozuk512', -1), ('nobet', 0), ('bozuk4000', -1), ('nobet', 0), ('bozukeksi', -1), ('nobet', 0), ('mfsbozuk', -7),
    ('tam', 1), ('sonbir', 1), ('sonbes', 1), ('bos', 0), ('eksi', 0), ('sonda', 0), ('sondabos', 0), ('asan', 0),
    ('alt', 0), ('sarar', 0), ('uzak', 0), ('satirbos', -1), ('nobet', 0), ('satirsifir', -1), ('korunan', 91),
    ('satirbir', -1), ('nobet', 0),
]
# QEMU'nun cortex-a72 saati 62,5 MHz'tir: MHz'e tam bölünmeyen frekans yalnız burada ölçülür.
MIMARI = {
    'arm': [('elf', GIRIS), ('icerik', 0), ('ardi', 92), ('tampencere', GIRIS), ('pencereasar', 0), ('dosyaeksi', 0),
            ('ikieksi', 0), ('ofseteksi', 0), ('tabloeksi', 0), ('yarimtablo', 0),
            ('yasiyor', 0), ('uyuyor', 0), ('bitmis', 1), ('yok', 1), ('liste', 1), ('sure', 200000000000),
            ('birghz', 9200000000000000), ('yarimmhz', 10000000), ('yavas', 1500000), ('frekans', 62500000),
            ('kayit', 0), ('saat', 1), ('kayitdisi', -22), ('sarar', 0)],
    'x86': [('kendisi', 0), ('hazir', 0), ('uyuyor', 0), ('durdu', 0), ('bitti', 1), ('olduruldu', 1), ('yok', 1),
            ('bosyuva', 1)],
}
# ad: (mimariler, kırmızıya dönmesi gereken satır, [(onarılmış, eski)])
BOZMA = {
    'yaz-siniri': (('arm', 'x86'), 'yaz512', [('        eğer n > 511 { ver 0 - 1; }\n', '')]),
    'oku-siniri': (('arm', 'x86'), 'sys512', [('boyut < 0 veya boyut > 511 { ver 0 - 1; }', 'boyut < 0 { ver 0 - 1; }')]),
    'mfs-yaz': (('arm', 'x86'), 'mfs513', [('    eğer boyut < 0 veya boyut > 512 { ver 0 - 4; }', '')]),
    'mfs-oku': (('arm', 'x86'), 'mfsbozuk', [('    eğer boyut < 0 veya boyut > 512 { ver 0 - 7; }', '')]),
    'pencere-bos': (('arm', 'x86'), 'korunan', [('    eğer len < 1 { ver 0; }', '')]),
    'pencere-son': (('arm', 'x86'), 'uzak', [('    eğer p >= kg_kul_max() { ver 0; }           // pencere sonu', '//'),
                                          ('len > kg_kul_max() - p {', '(p + len) > kg_kul_max() {')]),
    'pencere-sarma': (('arm', 'x86'), 'sarar', [('len > kg_kul_max() - p {', '(p + len) > kg_kul_max() {')]),
    'durum-x86': (('x86',), 'hazir', [('        eğer hedef<0 { ver 1; }\n', '        ver 1;\n')]),
    'durum-x86-bitmis': (('x86',), 'bitti', [('durum==KXS_BITTI veya durum==KXS_OLDURULDU { ver 1; }',
                                             'durum==KXS_OLDURULDU { ver 1; }')]),
    'durum-arm': (('arm',), 'bitmis', [('hedef!=0 ve kg_oku64(hedef+24)!=4 { bitti=0; }', 'hedef!=0 { bitti=0; }')]),
    'elf-sarma': (('arm',), 'sarar', [('rel > KELF_2MB veya msz > KELF_2MB - rel {', '(rel + msz) > KELF_2MB {')]),
    'elf-dosya': (('arm',), 'dosyaeksi', [('fsz < 0 veya fsz > msz {', 'fsz > msz {')]),
    'elf-ofset': (('arm',), 'ofseteksi', [('            eğer ofs < 0 { ver 0; }', '')]),
    'elf-tablo': (('arm',), 'tabloeksi', [(' veya (phoff < 0) {', ' {')]),
    'elf-baslik': (('arm',), 'yarimtablo', [('        eğer kelf_sektor_hazirla(base, ph) != 0 { ver 0; }\n', '')]),
    'sure': (('arm',), 'sure', [('kz_mikrosaniye(kg_oku64(r+48),kz_cntfrq())', 'kg_oku64(r+48)*1000000/kz_cntfrq()')]),
    'saat': (('arm',), 'saat', [('kg_yaz64(p+64,kz_mikrosaniye(kgic_sayac(),kz_cntfrq()))',
                               'kg_yaz64(p+64,kgic_sayac()/(kz_cntfrq()/1000000))')]),
    'mikrosaniye': (('arm',), 'birghz', [('tik/hz*1000000+(tik%hz)*1000000/hz', 'tik*1000000/hz')]),
}


def boz(kaynak, ad):
    for eski, yeni in BOZMA[ad][2]:
        if kaynak.count(eski) != 1:
            sys.exit(f'KIRMIZI: {ad} bozması uygulanamadı ({kaynak.count(eski)} eşleşme): {eski!r}')
        kaynak = kaynak.replace(eski, yeni)
    return kaynak


def kos(w, ad, bozma, derleyici):
    """(satırlar, tanı). Konuk bitmezse o ana kadarki satırlar döner."""
    duzenle = None
    if bozma:
        def duzenle(k):
            for b in bozma:
                k = boz(k, b)
            return k
    ek = w / 'konuk.kem'
    ek.write_bytes(b''.join((gb.KOK / 'tests/qemu' / f'cekirdek_sinir{a}_konuk.kem').read_bytes() for a in ('', '_' + ad)))
    imaj = gb.derle(w, ad, konuk=ek, duzenle=duzenle, derleyici=derleyici)
    disk, seri = w / 'disk.img', w / 'seri'
    disk.write_bytes(bytes(64 * 512))
    seri.write_bytes(b'')
    makine = (['qemu-system-aarch64', '-M', 'virt,gic-version=2', '-accel', 'tcg', '-cpu', 'cortex-a72']
              if ad == 'arm' else ['qemu-system-x86_64', '-M', 'microvm', '-accel', 'tcg', '-no-reboot'])
    komut = makine + ['-global', 'virtio-mmio.force-legacy=false', '-display', 'none', '-monitor', 'none', '-nic', 'none',
                      '-drive', f'file={disk},format=raw,if=none,id=d0', '-device', 'virtio-blk-device,drive=d0',
                      '-serial', f'file:{seri}', '-kernel', str(imaj)]
    tani = ''
    with (w / 'qemu.log').open('wb') as log, subprocess.Popen(komut, stdin=subprocess.DEVNULL, stdout=log, stderr=log) as p:
        try:
            veri = bekle('sınır satırları', seri.read_bytes, lambda b: SON in b or re.search(rb'ISTISNA|PANIK|HATA', b),
                         sure=20 if bozma else 60, surec=p, bildirim=seri)
            if SON not in veri:
                tani = 'çekirdek durdu'
        except (BeklemeAsimi, AssertionError) as hata:
            tani = str(hata).splitlines()[0]
        finally:
            p.kill()
    metin = seri.read_text(encoding='utf-8', errors='replace').replace('\r', '')
    return [(a, int(v)) for a, v in re.findall(r'^CS (\w+) (-?\d+)$', metin, re.M)], tani, metin


def kusur(ad, satir):
    """Beklenenle aynı sırada karşılaştır. Gelmeyen satır da kusurdur."""
    beklenen = OLAGAN + MIMARI[ad]
    kotu = [(b, satir[i] if i < len(satir) else None) for i, b in enumerate(beklenen)
            if i >= len(satir) or satir[i] != b]
    return kotu + [(None, s) for s in satir[len(beklenen):]]


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('mimari', choices=MIMARI)
    a.add_argument('--bozma', nargs='+', choices=BOZMA)
    a.add_argument('--bozmasiz', action='store_true')
    a.add_argument('--derleyici', default='build/codegen')
    v = a.parse_args()
    qemu = {'arm': 'qemu-system-aarch64', 'x86': 'qemu-system-x86_64'}[v.mimari]
    if not shutil.which(qemu):
        print(f'ATLANDI ({qemu} yok): çekirdek sınırları {v.mimari}')
        return
    turlar = [v.bozma] if v.bozma else [None]
    if not v.bozma and not v.bozmasiz:
        turlar += [[b] for b, (m, _, _) in BOZMA.items() if v.mimari in m]
    basarisiz = 0
    for bozma in turlar:
        with calisma_dizini(prefix='cekirdek-sinir-') as td:
            satir, tani, metin = kos(Path(td), v.mimari, bozma, v.derleyici)
        kotu = kusur(v.mimari, satir)
        if not bozma:
            print(f"  {v.mimari} sağlam: {len(satir)} satır, {len(kotu)} kusur {tani}", flush=True)
            for b, g in kotu:
                print(f'    beklenen {b}, gelen {g}')
            if kotu or tani:
                sys.exit(f'KIRMIZI: çekirdek sınırı {v.mimari}\n{metin[-1500:]}')
            continue
        for b in bozma:
            # Gelmeyen satır yalnız konuk tam o satırda durduysa sayılır.
            ilk = BOZMA[b][1]
            tuttu = any(k is not None and k[0] == ilk and (g is not None or kotu[0][0] == k) for k, g in kotu)
            print(f"  {v.mimari} bozma {b}: {ilk} {'kırmızı' if tuttu else 'YEŞİL KALDI'} {tani}", flush=True)
            basarisiz += not tuttu
        if len(bozma) > 1:
            print(metin)
    if basarisiz:
        sys.exit(f'=== çekirdek sınırı {v.mimari}: BAŞARISIZ ({basarisiz}) ===')
    print(f'=== çekirdek sınırı {v.mimari}: geçti ===')


if __name__ == '__main__':
    main()
