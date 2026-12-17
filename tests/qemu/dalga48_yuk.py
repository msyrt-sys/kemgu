"""Mevcut QEMU kapılarını iki konak CPU'sunda sürekli TCG yüküyle ölçer."""
import argparse
import csv
import os
from contextlib import ExitStack
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from time import monotonic

from cpu_cekisme import cpu_mesgul

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / 'tools/kapi'), str(KOK / 'test')]
from make_tarifleri import make_programi, onkosul_agaci, tarifleri_oku
from siniflar import dogrula
from zaman_raporu import butceleri_oku, kayitlari_oku

# Konuğun kendi başarı satırında bir girdi için "atlandı" denebilir.
# Yalnız harness'ın kapı yürütmesine ilişkin bildirimleri karar say.
ATLAMA = re.compile(
    r'^[ \t]*(?:\([ \t]*)?(?:atland[ıi]\b|(?:qemu|ovmf|kvm)\b[^\n]*'
    r'\b(?:yok|bulunamad[ıi])\b[^\n]*\batland[ıi]\b)',
    re.IGNORECASE | re.MULTILINE,
)

# Dalga 49'da 8257x/igb ve RTL8139 koşularını ayrı çalışma yürütür.
DALGA49_AYRI = {'calistir_bm_x86_nic_matris'}
SMP_ILERLEME = {'calistir_arm_smp', 'calistir_arm_smp_kilit',
                 'calistir_arm_smp_paralel', 'calistir_arm_smp_asiri',
                 'calistir_bm_x86_smp_kilit', 'calistir_bm_x86_smp_bellek'}
ILERLEME = re.compile(r'^YUK_ILERLEME (tamam|sure-siniri|bant-disi|esik-disi)$', re.MULTILINE)
ACILIS = 'calistir_bm_x86_acilis_suresi'
BASARIM = {ACILIS}
ACILIS_BASLIK = re.compile(r'^Süreç derleyicisi: build/(kemgu|codegen);', re.MULTILINE)
ACILIS_MEDYAN = re.compile(r'^ACILIS_MEDYAN host=(\d+\.\d+) konuk=(\d+\.\d+) ', re.MULTILINE)
ACILIS_SUTUNLAR = ('kemgu_host_ms', 'kemgu_konuk_ms', 'codegen_host_ms', 'codegen_konuk_ms')


HEDEFLER = {
    'http': ('Makefile', 'calistir_bm_x86_http', 'NIC', ('HTTP NVMe ve AHCI',)),
    'alarm': ('tests/drivers/Makefile.drivers', 'dalga45-saat-alarm', 'dalga43-saat-alarm',
              ('DALGA45 SAAT hda', 'DALGA45 SAAT ac97')),
    'hlt': ('tests/drivers/Makefile.drivers', 'dalga51-bos', 'dalga51-yuva',
            ('{"klavye": "ps2", "smp": 4,',)),
}


def yuk_konuklari(yonetim, sabitle, dizin, adet):
    # Sıfırlama vektöründe JMP $ çalışır. Konukta ağ, disk ve seri aygıt yoktur.
    bios = dizin / 'yuk.bin'
    kod = bytearray(65536)
    kod[-16:-14] = bytes((0xeb, 0xfe))
    bios.write_bytes(kod)
    gunluk = yonetim.enter_context((dizin / 'yuk.log').open('wb'))
    komut = [*sabitle, 'qemu-system-x86_64', '-machine', 'pc,accel=tcg',
             '-m', '16M', '-bios', str(bios), '-nodefaults', '-nic', 'none',
             '-display', 'none', '-monitor', 'none', '-serial', 'none', '-no-reboot']
    surecler = []
    for _ in range(adet):
        surec = subprocess.Popen(komut, stdout=gunluk, stderr=subprocess.STDOUT)
        yonetim.callback(durdur, surec)
        surecler.append(surec)
    return surecler


def durdur(surec):
    if surec.poll() is None:
        surec.kill()
    surec.wait()


def derleyici_sonuclari(cikti, ad, isaretler):
    ayirac = rf'^{re.escape(ad)} turu build/(kemgu|codegen) \(rc=(\d+)\)$'
    basliklar = list(re.finditer(ayirac, cikti, re.M))
    sonuc = {}
    for i, baslik in enumerate(basliklar):
        son = basliklar[i + 1].start() if i + 1 < len(basliklar) else len(cikti)
        satirlar = cikti[baslik.end():son].splitlines()
        tam = all(sum(s.startswith(i) for s in satirlar) == 1 for i in isaretler)
        sonuc[baslik[1]] = int(baslik[2]) or int(not tam)
    return tuple(sonuc.get(d, 'eksik') for d in ('kemgu', 'codegen'))


def kapi_kos(komut, ortam, log, cpular):
    tamamlanan = None
    with log.open('wb') as gunluk:
        def calistir(_):
            nonlocal tamamlanan
            tamamlanan = subprocess.run(komut, env=ortam, stdout=gunluk, stderr=subprocess.STDOUT)

        bas = monotonic()
        # Yük yüzdesi, testten önce ve sonra alınan sayaçların farkıdır.
        oran = cpu_mesgul(cpular, uyku=calistir)
        sure = monotonic() - bas
    return tamamlanan.returncode, sure, oran


def tarama_plani(kok):
    tarifler = tarifleri_oku(kok)
    siniflar = dogrula(tarifler)
    butce_yolu = kok / 'test/kapi_butce.tsv'
    butceler = butceleri_oku(butce_yolu)
    with butce_yolu.open(encoding='utf-8', newline='') as girdi:
        qemu_butceleri = {s['kapi'] for s in csv.DictReader(girdi, delimiter='\t')
                         if s['kategori'].startswith('qemu-')}
    adaylar = {ad for ad, sinif in siniflar.items()
               if sinif.endswith('-qemu') or ad in qemu_butceleri}
    # Sınıflandırma koşucu yerleşimini de kapsar. Konak Ethernet birim
    # testi ile yalnız Spark imajını inceleyen tarif QEMU başlatmaz.
    adaylar -= {'calistir_ag_es', 'calistir_spark_imaj_denetimi'}
    # Bileşik kapı üzerinden de ayrı çalışmaya ait kapılar başlatılmaz.
    adaylar = {ad for ad in adaylar if not ({ad} | onkosul_agaci(tarifler, ad)) & DALGA49_AYRI}
    for ad in sorted(adaylar):
        # Alt bölümün bütçesi ayrı belirtilmemişse üst kapının bütçesi
        # kendi ölçümüne kopyalanmaz. Üst kapı kendi toplamıyla raporlanır.
        alt = onkosul_agaci(tarifler, ad) & adaylar
        yield ad, 'başarım' if ad in BASARIM else siniflar[ad], butceler.get(ad), alt


def acilis_olcumleri(cikti):
    basliklar = list(ACILIS_BASLIK.finditer(cikti))
    if sorted(b[1] for b in basliklar) != ['codegen', 'kemgu']:
        return ()
    olcumler = {}
    for i, baslik in enumerate(basliklar):
        son = basliklar[i + 1].start() if i + 1 < len(basliklar) else len(cikti)
        medyanlar = ACILIS_MEDYAN.findall(cikti[baslik.end():son])
        if len(medyanlar) != 1:
            return ()
        olcumler[baslik[1]] = tuple(map(float, medyanlar[0]))
    return (*olcumler['kemgu'], *olcumler['codegen'])


def tur_olc(ad, kapsanan, dizin, make_rc, cpu_orani, yuk_yasiyor):
    zaman_yolu = dizin / 'zaman.tsv'
    zaman = kayitlari_oku(zaman_yolu) if zaman_yolu.is_file() else None
    cikti = (dizin / 'make.log').read_text(encoding='utf-8', errors='replace')
    qemu = dizin / 'qemu'
    qemu_sayilari = {hedef: len(yol.read_text(encoding='utf-8').splitlines())
                     for hedef in kapsanan
                     if (yol := qemu / f'{hedef}.tsv').is_file()}
    qemu_sayisi = qemu_sayilari.get(ad) or sum(qemu_sayilari.values())
    yuk = yuk_yasiyor and cpu_orani >= 0.90
    sure = None
    if zaman:
        olculen = {ad} if qemu_sayilari.get(ad) else kapsanan
        sureler = [zaman.sureler[k] for k in olculen if k in zaman.sureler]
        if sureler:
            sure = sum(sureler)
    hata = (make_rc != 0 or not qemu_sayisi or sure is None or bool(ATLAMA.search(cikti))
            or bool(zaman and zaman.hatalar & kapsanan) or not yuk)
    ilerleme = ''
    if ad in SMP_ILERLEME:
        durumlar = ILERLEME.findall(cikti)
        hata = hata or not durumlar
        ilerleme = '+'.join(sorted(set(durumlar)))
    olcum = acilis_olcumleri(cikti) if ad == ACILIS else ()
    if ad in BASARIM and not olcum:
        hata = True
    return hata, sure, qemu_sayisi, yuk, ilerleme, olcum


def tara(plan, cpular, turlar, adet, kok):
    sabitle = ['taskset', '-c', ','.join(map(str, sorted(cpular)))]
    ortam = {**os.environ, 'KEMGU_TAM_TAKIM': '1', 'PYTHONDONTWRITEBYTECODE': '1',
             'KEMGU_YUK_TARAMASI': '1'}
    # İşçi veya üst make'in iş sunucusu/önkoşul seçenekleri taramaya taşınmaz.
    for ad in ('MAKEFLAGS', 'MFLAGS', 'MAKEOVERRIDES', 'KOSUCU'):
        ortam.pop(ad, None)
    kok.mkdir(parents=True, exist_ok=True)
    dizin = Path(tempfile.mkdtemp(prefix='tara-', dir=kok)).resolve()
    print(f'Tarama: {len(plan)} kapı, CPU {sorted(cpular)}, {adet} yük konuğu, kayıt {dizin}', flush=True)
    kirmizi = False
    with ExitStack() as yonetim:
        yuk_kok = dizin / 'yuk'
        yuk_kok.mkdir()
        surecler = yuk_konuklari(yonetim, sabitle, yuk_kok, adet)
        if cpu_mesgul(cpular) < 0.90 or any(s.poll() is not None for s in surecler):
            print('Başlangıçta sürekli konak yükü doğrulanamadı.', file=sys.stderr, flush=True)
            return 1
        with (dizin / 'ozet.csv').open('w', encoding='utf-8', newline='') as tablo, \
                (dizin / 'turlar.csv').open('w', encoding='utf-8', newline='') as ham:
            ozet, turlar_yaz = csv.writer(tablo), csv.writer(ham)
            ozet.writerow(('kapi', 'sinif', 'deneme', 'hata', 'en_yavas_sn', 'butce_sn', 'butce_orani',
                            'ilerleme', 'olcum_hatasi', *(f'en_yavas_{s}' for s in ACILIS_SUTUNLAR)))
            turlar_yaz.writerow(('kapi', 'tur', 'make_rc', 'hata', 'tarif_sn', 'duvar_sn',
                                 'cpu_mesgul', 'yuk', 'qemu_baslatma', 'ilerleme',
                                 'olcum_hatasi', *ACILIS_SUTUNLAR))
            tablo.flush()
            ham.flush()
            for ad, sinif, butce, kapsanan in plan:
                hata_sayisi = 0
                sureler = []
                ilerlemeler = set()
                olcumler = []
                basarim = sinif == 'başarım'
                for tur in range(1, turlar + 1):
                    tur_yolu = dizin / ad / f'{tur:03}'
                    tur_yolu.mkdir(parents=True)
                    komut = [*sabitle, make_programi(), '-j1', '--output-sync=target',
                             f'ZAMAN_KAYDI={tur_yolu / "zaman.tsv"}',
                             f'KEMGU_QEMU_KAYIT_DIZINI={tur_yolu / "qemu"}', ad]
                    rc, duvar, cpu_orani = kapi_kos(komut, ortam, tur_yolu / 'make.log', cpular)
                    hata, sure, qemu_sayisi, yuk, ilerleme, olcum = tur_olc(
                        ad, kapsanan, tur_yolu, rc, cpu_orani,
                        all(s.poll() is None for s in surecler))
                    hata_sayisi += hata
                    if sure is not None:
                        sureler.append(sure)
                    if ilerleme:
                        ilerlemeler.update(ilerleme.split('+'))
                    if olcum:
                        olcumler.append(olcum)
                    turlar_yaz.writerow((ad, tur, rc, '' if basarim else int(hata), sure, f'{duvar:.3f}',
                                         f'{cpu_orani:.3f}', int(yuk), qemu_sayisi, ilerleme,
                                         int(hata) if basarim else '', *(olcum or ('',) * len(ACILIS_SUTUNLAR))))
                    ham.flush()
                    ilerleme_yazisi = f', ilerleme={ilerleme}' if ilerleme else ''
                    print(f'{ad} {tur}/{turlar}: make={rc}, QEMU={qemu_sayisi}, '
                          f'yük={cpu_orani:.1%}, {duvar:.1f} sn{ilerleme_yazisi}', flush=True)
                    if not yuk:
                        break
                en_yavas = max(sureler, default=None)
                oran = f'{en_yavas / butce:.4f}' if en_yavas is not None and butce else ''
                en_yavas_olcum = [max(sutun) for sutun in zip(*olcumler)] if olcumler else [''] * len(ACILIS_SUTUNLAR)
                ozet.writerow((ad, sinif, tur, '' if basarim else hata_sayisi, en_yavas, butce, oran,
                               '+'.join(sorted(ilerlemeler)), hata_sayisi if basarim else '', *en_yavas_olcum))
                tablo.flush()
                kirmizi |= hata_sayisi != 0
                if not yuk:
                    print('Sürekli konak yükü doğrulanamadı.', file=sys.stderr, flush=True)
                    return 1
    return int(kirmizi)


def kos(hedef, cpular, turlar, adet, kok):
    sabitle = ['taskset', '-c', ','.join(map(str, sorted(cpular)))]
    ortam = {**os.environ, 'KEMGU_TAM_TAKIM': '1', 'PYTHONDONTWRITEBYTECODE': '1'}
    kok.mkdir(parents=True, exist_ok=True)
    dizin = Path(tempfile.mkdtemp(prefix=f'{hedef}-', dir=kok))
    if hedef == 'arm':
        from dalga48_arm_kilit import imajlari_kur

        kapi, calistirici = 'calistir_arm_smp_asiri', 'ARM SMP'
        isaretler = ('ARM bekleme CNTVCT=',)
        imajlar = imajlari_kur(dizin)
        komut = [*sabitle, sys.executable, '-B', 'tests/qemu/dalga48_arm_kilit.py', *imajlar]
    else:
        makefile, kapi, calistirici, isaretler = HEDEFLER[hedef]
        # -j1 iki CPU'ya sabitli make'i sınırlar, NIC'in yerleşik C/self çiftini korur.
        komut = [*sabitle, 'make', '-f', makefile, '-j1', '--output-sync=target', kapi]
    print(f'{kapi}, CPU {sorted(cpular)}, {adet} yük konuğu, kayıt {dizin}', flush=True)
    hata = 0
    with ExitStack() as yonetim:
        surecler = yuk_konuklari(yonetim, sabitle, dizin, adet)
        tablo = yonetim.enter_context((dizin / 'turlar.tsv').open('w', encoding='utf-8', newline=''))
        yaz = csv.writer(tablo, delimiter='\t')
        yaz.writerow(('tur', 'make_rc', 'kemgu_rc', 'codegen_rc', 'sure_sn', 'cpu_mesgul', 'yuk_durumu'))
        for tur in range(1, turlar + 1):
            log = dizin / f'{tur:03}.log'
            rc, sure, oran = kapi_kos(komut, ortam, log, cpular)
            cikti = log.read_text(encoding='utf-8', errors='replace')
            sonuclar = derleyici_sonuclari(cikti, calistirici, isaretler)
            tam = sonuclar == (0, 0)
            yuk = all(s.poll() is None for s in surecler) and oran >= 0.9
            hata += int(rc != 0 or not tam or not yuk)
            yaz.writerow((tur, rc, *sonuclar, f'{sure:.3f}', f'{oran:.3f}', int(yuk)))
            tablo.flush()
            print(f'{hedef} {tur}/{turlar}: rc={rc}, C/self={sonuclar}, CPU={oran:.1%}, '
                  f'yük={int(yuk)}, {sure:.1f} sn', flush=True)
            if not yuk:
                print(f'Yük doğrulanamadı. Tamamlanan tur {tur}/{turlar}.', flush=True)
                return 1
    print(f'{hedef}: {hata}/{turlar} başarısız', flush=True)
    return int(hata != 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('hedef', choices=(*HEDEFLER, 'arm', 'tara'))
    ap.add_argument('--tur', type=int)
    ap.add_argument('--cpu', type=int, nargs=2, metavar=('CPU1', 'CPU2'))
    ap.add_argument('--konuk', type=int, default=2)
    ap.add_argument('--kapi', action='append', help='Taramayı seçilen kapılara daralt')
    ap.add_argument('--listele', action='store_true', help='Taramayı başlatmadan kapıları yaz')
    args = ap.parse_args()
    uygun = os.sched_getaffinity(0)
    cpular = set(args.cpu or sorted(uygun)[:2])
    if len(cpular) != 2 or not cpular <= uygun:
        ap.error('İki farklı ve kullanılabilir CPU gerekli')
    turlar = args.tur if args.tur is not None else 10
    if turlar < 1 or args.konuk < 2:
        ap.error('En az bir tur ve iki yük konuğu gerekli')
    os.chdir(KOK)
    if args.hedef != 'tara':
        if args.kapi or args.listele:
            ap.error('--kapi ve --listele yalnız tara ile kullanılır')
        return kos(args.hedef, cpular, turlar, args.konuk, Path('build/dalga48/yuk'))
    plan = list(tarama_plani(KOK))
    if args.kapi:
        eksik = set(args.kapi) - {ad for ad, *_ in plan}
        if eksik:
            ap.error(f'Tarama planında bulunmayan kapılar: {", ".join(sorted(eksik))}')
        plan = [satir for satir in plan if satir[0] in args.kapi]
    if not plan:
        ap.error('Tarama planı boş')
    if args.listele:
        for ad, sinif, butce, _ in plan:
            print(f'{ad}\t{sinif}\t{butce or ""}')
        return 0
    if turlar < 10 and not args.kapi:
        ap.error('Tam tarama kapı başına en az 10 tur gerektirir')
    for arac in ('qemu-system-x86_64', 'qemu-system-aarch64', 'taskset'):
        if not shutil.which(arac):
            ap.error(f'{arac} bulunamadı')
    return tara(plan, cpular, turlar, args.konuk, Path('build/dalga49/yuk'))


if __name__ == '__main__':
    raise SystemExit(main())
