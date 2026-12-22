"""Dalga 43 mutasyon kaydını, QEMU ekran örneklerini ve değişiklik kapsamını denetle."""

import argparse
from pathlib import Path
import re
import struct
from dalga42_envanter import surucu_tarifleri
import subprocess


KOK = Path(__file__).resolve().parents[2]
BELGE = KOK / 'docs/drivers/codex43_mutasyon.md'
EKRANLAR = KOK / 'docs/drivers/dalga43_ekranlar'
SON_BOLUM = 18
EK_ADEDI = 4
SATIR = re.compile(r'^\| (?:\d+|Ek [1-4]) \|')
GOREV_67 = 'otomasyon/chatgpt/CODEX_GOREV_67.md'
GOREV_68 = 'otomasyon/chatgpt/CODEX_GOREV_68.md'
GOREV_72 = 'otomasyon/chatgpt/CODEX_GOREV_72.md'
GOREV_70 = 'otomasyon/chatgpt/CODEX_GOREV_70.md'
GOREV_71 = 'otomasyon/chatgpt/CODEX_GOREV_71.md'
GOREV_73 = 'otomasyon/chatgpt/CODEX_GOREV_73.md'
GOREV_74 = 'otomasyon/chatgpt/CODEX_GOREV_74.md'
GOREV_75 = 'otomasyon/chatgpt/CODEX_GOREV_75.md'
GOREVLER = {
    GOREV_75: '3c985914',
    GOREV_74: 'b1afc0ca',
    GOREV_73: '89c9ba54',
    GOREV_72: '5464233d',
    GOREV_71: '22941a25',
    GOREV_70: '62248610',
    GOREV_68: '16719a77',
    GOREV_67: 'dfba7f13',
    'otomasyon/chatgpt/CODEX_GOREV_43.md': 'ca320748',
    'otomasyon/chatgpt/CODEX_GOREV_44.md': '30871082',
    'otomasyon/chatgpt/CODEX_GOREV_45.md': '4d0aaac3',
    'otomasyon/chatgpt/CODEX_GOREV_46.md': '9be25280',
    'otomasyon/chatgpt/CODEX_GOREV_47.md': 'b08b9f72',
    'otomasyon/chatgpt/CODEX_GOREV_48.md': 'c0384d8f',
    'otomasyon/chatgpt/CODEX_GOREV_49.md': '6d76b490',
    'otomasyon/chatgpt/CODEX_GOREV_50.md': '925a7052',
    'otomasyon/chatgpt/CODEX_GOREV_51.md': 'd8c6460f',
    'otomasyon/chatgpt/CODEX_GOREV_52.md': 'bf8ed2bb',
    'otomasyon/chatgpt/CODEX_GOREV_53.md': 'deb729ff',
    'otomasyon/chatgpt/CODEX_GOREV_54.md': '7515ab06',
    'otomasyon/chatgpt/CODEX_GOREV_55.md': 'c4f44e06',
    'otomasyon/chatgpt/CODEX_GOREV_56.md': 'dc0fedd4',
    'otomasyon/chatgpt/CODEX_GOREV_57.md': '40017f39',
    'otomasyon/chatgpt/CODEX_GOREV_58.md': 'ed65e03d',
    'otomasyon/chatgpt/CODEX_GOREV_59.md': '2e17f5f8',
    'otomasyon/chatgpt/CODEX_GOREV_60.md': '7db0b063',
    'otomasyon/chatgpt/CODEX_GOREV_61.md': 'ce6f19a6',
    'otomasyon/chatgpt/CODEX_GOREV_62.md': 'a7372aee',
    'otomasyon/chatgpt/CODEX_GOREV_63.md': 'd1160843',
    'otomasyon/chatgpt/CODEX_GOREV_64.md': '6a8043e5',
    'otomasyon/chatgpt/CODEX_GOREV_65.md': 'b3fc0206',
    'otomasyon/chatgpt/CODEX_GOREV_66.md': '54121cff',
    'otomasyon/chatgpt/CODEX_GOREV_69.md': 'cbebb5da',
}


def kapsam():
    # Ortak atadan ölçerek ana dalda sonradan eklenen yolları PR kapsamına katma.
    taban = subprocess.check_output(['git', 'merge-base', 'origin/main', 'HEAD'],
                                    cwd=KOK, text=True).strip()
    fark = subprocess.check_output(['git', 'diff', '--name-only', taban, '--'],
                                   cwd=KOK, text=True).splitlines()
    izin = re.compile(r'^(?:test/kapi_haritasi\.tsv$|test/ornekler/[^/]+\.kem$|runtime/[^/]+\.kem$|'
                      r'(?:runtime/mimari|drivers|tests|test/kullanici|tools|belgeler|boot|docs)/)')
    korunan = {'runtime/kem_heap.kem', 'runtime/kem_tahliye.kem'}
    # Pi ve dayanıklılık kapıları için 67 ve 68. dalgalarda Makefile kapsamda.
    # Görev dosyası da aşağıda ilk commit ile karşılaştırılır.
    kayit = GOREV_67 in fark or GOREV_68 in fark
    if GOREV_70 in fark or GOREV_71 in fark or GOREV_73 in fark:
        # 70, henüz birleştirilmemiş 68 tabanını taşıyabilir.
        kayit = True
        yasak70 = re.compile(r'^(?:drivers/(?:usb/|mavlink/|ag/i219\.kem$)|'
                             r'tests/(?:drivers/(?:mavlink/|ag/i219)|qemu/[^/]*mavlink)|'
                             r'belgeler/KEMGU_Drone_Baglantisi\.md$|'
                             r'runtime/mimari/x86_64/kem_acpi_uefi\.kem$|'
                             r'test/ornekler/kem_os_x86_blok_ortak\.kem$)')
        korunan.update(yol for yol in fark if yasak70.match(yol))
    elif kayit:
        yasak = re.compile(r'^(?:drivers/(?:usb/|kripto/|ag/(?:tls_|ssh_|gizli|i219\.kem$))|'
                           r'tests/(?:.*/)?gizli|tools/gizli/|tests/drivers/ag/i219|'
                           r'runtime/mimari/x86_6[78]/kem_acpi_uefi\.kem$|'
                           r'test/ornekler/kem_os_x86_blok_ortak\.kem$)')
        korunan.update(yol for yol in fark if yasak.match(yol))
    if GOREV_75 in fark:
        # H5 görev kaydının ikinci commit'i A bölümünü ayırdı.
        kayit = True
        korunan.update({
            'runtime/mimari/x86_64/kem_surec_hw.kem', 'runtime/mimari/arm64/kem_surec_hw.kem',
            'test/kullanici/surecden.kem', 'tests/drivers/uygulama/ps_qmp.py',
            'tests/qemu/arm_deney_derle.py',
        })
    if GOREV_74 in fark:
        # Yük kapısı kök Makefile'da, eşlemeleri yalnız kendi harita parçasında.
        kayit = True
        korunan.update(yol for yol in fark if yol.startswith((
            'drivers/usb/', 'drivers/ag/i219.kem', 'tests/drivers/ag/i219',
            'runtime/mimari/x86_64/kem_acpi_uefi.kem', 'test/ornekler/kem_os_x86_blok_ortak.kem',
            'boot/efi/', 'tools/g6/', 'tools/kapi/', 'tests/drivers/uart/dalga58_pxe.py',
            'tests/drivers/Makefile.drivers', 'tests/drivers/mk/')))
    if GOREV_73 in fark:
        korunan.update(yol for yol in fark if yol.startswith((
            'tools/editor/', 'tools/linguist/', 'tests/editor/', 'belgeler/Linguist_Basvurusu.md')))
    # Editör kapısı kök Makefile'a bağlanır. Dalga 69'dan devralınan
    # sürücü değişikliklerini 72'nin kendi değişikliklerinden ayır.
    editor = GOREV_72 in fark
    if editor:
        yasak72 = re.compile(r'^(?:drivers/(?:usb/|mavlink/|ag/i219\.kem$)|'
                             r'tests/(?:drivers/(?:ag/i219|mavlink/|mk/|Makefile\.drivers$)|qemu/[^/]*mavlink)|'
                             r'tools/kapi/|test/kapi_haritasi\.d/|belgeler/KEMGU_Drone_Baglantisi\.md$|'
                             r'runtime/mimari/x86_64/kem_acpi_uefi\.kem$|'
                             r'test/ornekler/kem_os_x86_blok_ortak\.kem$)')
        degisen = subprocess.check_output(['git', 'diff', '--name-only', GOREVLER[GOREV_72], '--'],
                                          cwd=KOK, text=True).splitlines()
        korunan.update(yol for yol in degisen if yasak72.match(yol))
    # Dalga 71 bölüm 5 eski tekil tabloyu bu dizine taşıdı; dalga 72 satırları da orada.
    disarida = [yol for yol in fark if yol not in GOREVLER and
                not ((GOREV_71 in fark or GOREV_73 in fark or editor) and re.fullmatch(r'test/kapi_haritasi\.d/[^/]+\.tsv', yol)) and
                not (GOREV_75 in fark and yol in ('test/kapi_haritasi.d/11-donanim.tsv',
                                                   'test/kapi_haritasi.d/75-dayanim.tsv',
                                                   'test/olcum/kapi_disarida.tsv')) and
                not (GOREV_74 in fark and yol == 'test/kapi_haritasi.d/74-yuk.tsv') and
                not ((kayit or editor) and yol == 'Makefile') and
                (yol in korunan or not izin.match(yol))]
    if disarida:
        raise ValueError(f'Kapsam dışı yollar {disarida}')
    for gorev in set(fark) & GOREVLER.keys():
        ayni = subprocess.run(['git', 'diff', '--quiet', GOREVLER[gorev], '--', gorev], cwd=KOK)
        if ayni.returncode:
            raise ValueError(f'Claude görev dosyası değişti ({gorev})')
    return len(fark)


def denetle(envanter):
    makefile = surucu_tarifleri(KOK/'tests/drivers/Makefile.drivers')
    hedefler = {hedef for grup in re.findall(r'^([\w. -]+):', makefile, re.M) for hedef in grup.split()}
    sira = []
    for satir in envanter.read_text(encoding='utf-8').splitlines():
        if not SATIR.match(satir):
            continue
        bolum, kapi, mutasyon, beklenen, ham = (s.strip() for s in satir.split('|')[1:-1])
        if not all((kapi, mutasyon, beklenen, ham)):
            raise ValueError(f'{bolum} bölümünde mutasyon kaydı eksik')
        hedef = kapi.strip('`')
        if hedef not in hedefler:
            raise ValueError(f'{bolum} bölümünde kapı bulunamadı ({hedef})')
        if not re.fullmatch(r'`[\w.-]+\.log`(?:, `[\w.-]+\.log`)*', ham):
            raise ValueError(f'{bolum} bölümünde ham günlük adı geçersiz')
        sira.append(bolum)
    beklenen = [str(i) for i in range(1, SON_BOLUM+1)] + [f'Ek {i}' for i in range(1, EK_ADEDI+1)]
    if sira != beklenen:
        raise ValueError(f'Bölüm sırası farklı. Beklenen {beklenen}, bulunan {sira}')
    ekranlar = sorted(EKRANLAR.glob('[0-9][0-9]_*.png'))
    ekler = sorted(EKRANLAR.glob('ek[0-9][0-9]_*.png'))
    if ([p.name[:2] for p in ekranlar] != [f'{i:02}' for i in range(1, SON_BOLUM+1)] or
            [p.name[2:4] for p in ekler] != [f'{i:02}' for i in range(1, EK_ADEDI+1)]):
        raise ValueError('Bölüm ekranlarının sırası farklı')
    for p in ekranlar + ekler:
        with p.open('rb') as dosya:
            baslik = dosya.read(24)
        if baslik[:16] != b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR' or not all(struct.unpack('>II', baslik[16:])):
            raise ValueError(f'Geçersiz PNG {p.name}')
    print(f'Dalga 43 envanteri {len(sira)} mutasyon ve ekran örneğini doğruladı, {kapsam()} kapsam yolu', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--envanter', type=Path, default=BELGE)
    a = p.parse_args()
    try:
        denetle(a.envanter)
    except ValueError as e:
        raise SystemExit(str(e))
