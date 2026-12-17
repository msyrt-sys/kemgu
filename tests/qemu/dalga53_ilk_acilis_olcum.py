"""Hesabı olan x86 konuğunda ilk açılış denetiminin TSC maliyeti."""

import argparse
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import monotonic_ns

from dalga12_imaj import DATA, ESP, gpt
from dalga12_kahin import boot, wait_for
from dalga41_kur_qemu import acilis_konsolu, imaj, komut
from dalga42_masaustu_kahin import uygulama_hucre
from dalga43_surec import CEKIRDEK, cekirdek_derle
from dalga51_guncel import kurulu_esp
from fat_yazici import bolum
from surec_elf import derle
from surec_imaj import dosyali_fat
from uefi_imaj import hazirla_uefi

KAYNAK = Path('test/kullanici/masaustu.kem')
PAROLA = 'olcum5319'
TANIK = '/ram/d53-acilis'
BAS = '        değişken ilk: tam64=sis_masa_ayar_yaz(10,0,0);'
SON = '            masa_ilk_acilis(olay,ilk==1);\n        }'


def olcum_elf(w, derleyici, denetim, gecikme):
    kaynak = w / 'masaustu.kem'
    metin = KAYNAK.read_text()
    assert metin.count(BAS) == 1 and metin.count(SON) == 1
    baslangic = '        değişken d53_bas: tam64=masa_profil_saat();\n'
    if gecikme:
        baslangic += '        sis_uyu(25);\n'
    sorgu = BAS if denetim else '        değişken ilk: tam64= -1;'
    olcum = f'''
        değişken d53_sure: tam64=masa_profil_saat()-d53_bas;
        değişken d53_yazi: metin=metin_birlestir(tam_metin(d53_sure),kod_metin(10));
        değişken d53_dosya: tam64=sis_ac("{TANIK}",35);
        eğer d53_dosya<0 {{ ver 3; }}
        değişken d53_uzunluk: tam64=metin_uzunluk(d53_yazi) olarak tam64;
        değişken d53_n: tam64=kag_hepsini_yaz(d53_dosya,sis_metin_adres(d53_yazi),d53_uzunluk);
        eğer sis_kapat(d53_dosya)<0 veya d53_n!=d53_uzunluk {{ ver 3; }}
'''
    kaynak.write_text(metin.replace(BAS, baslangic + sorgu).replace(SON, SON + olcum.rstrip()))
    elf = w / 'masaustu.elf'
    derle(derleyici, kaynak, elf)
    return elf


def disk_yap(w, cekirdek, veri, masa, *, bos=False):
    esp_gpt = w / 'esp-gpt.img'
    ayar = b'ag_ipv4=dhcp\nilk_acilis=dil:tr klavye:tr-q saat:UTC kaynak:-\n'
    hazirla_uefi(esp_gpt, cekirdek / 'esp/EFI/BOOT/BOOTX64.EFI', cekirdek / 'k.elf',
                 masaustu=masa.read_bytes(), tani_ayar=None if bos else ayar)
    esp = w / 'esp.fat'
    esp.write_bytes(bolum(esp_gpt))
    sonuc, _ = gpt(w / 'kurulu.img', [(esp, 0, ESP), (veri, 0, DATA)])
    kurulu_esp(sonuc)
    return sonuc


def giris(c):
    c.input('ada')
    uygulama_hucre(c, 64, 68, 'Parola (gizli)', on=0xffffff)
    c.input(PAROLA)
    wait_for(c.p, lambda: b'GIRIS ada\n' in c.output())


def olc(w, disk, nvme, sata):
    bas = []
    with boot(w, disk, nvme, sata, acilis='nvme', xhci=False, klavye='ps2',
              gop_coz=(1280, 800), ag_aygitlari=('-nic', 'none'), qemu_ek=('-snapshot',),
              baslatma=lambda: bas.append(monotonic_ns())) as (q, p, seri):
        c = acilis_konsolu(w, q, p, seri)
        uygulama_hucre(c, 64, 40, 'KEMGU Yerel Oturum', on=0xffffff, arka=0x326fb2)
        login_ms = (monotonic_ns() - bas[0]) / 1e6
        cekirdek_ms = c.sayi('ks_acilis_ms')
        cevrim_ms = c.sayi('kap_tsc_ms')
        assert cekirdek_ms > 0 and cevrim_ms > 0
        giris(c)
        uygulama_hucre(c, 8, 784, ' KEMGU', arka=0x384c65)
        konum = len(c.output())
        c.vurus('esc', 'ctrl', 'shift')
        wait_for(p, lambda: c.output()[konum:].endswith(b'KABUK_HAZIR\n'))
        cikti = komut(c, f'cat {TANIK}')
        cevrim = int(cikti.removesuffix(b'KABUK_HAZIR\n'))
        assert 0 < cevrim < cevrim_ms * 1000, cikti
    return cevrim / cevrim_ms, cekirdek_ms, login_ms


def bos_esp_kos(cekirdek, disk, nvme, sata):
    with boot(cekirdek, disk, nvme, sata, acilis='nvme', xhci=False, klavye='ps2',
              gop_coz=(1280, 800), ag_aygitlari=('-nic', 'none')) as (q, p, seri):
        c = acilis_konsolu(cekirdek, q, p, seri)
        uygulama_hucre(c, 64, 40, 'KEMGU Yerel Oturum', on=0xffffff, arka=0x326fb2)
        giris(c)
        for ad in ('Dil', 'Klavye düzeni', 'Saat dilimi', 'Ağ'):
            uygulama_hucre(c, 32, 64, ad, on=0xffffff)
            if ad != 'Ağ':
                c.vurus('ret')
        c.vurus('esc')
        uygulama_hucre(c, 8, 784, ' KEMGU', arka=0x384c65)


def kos(w, derleyici, cift, gecikme):
    cekirdek = w / 'cekirdek'
    cekirdek_derle(cekirdek, derleyici, CEKIRDEK)
    tuz = '83956f4512f0b2744d69db2347f1beaa'
    ozet = sha256((tuz + PAROLA).encode()).hexdigest()
    veri = w / 'veri.fat'
    dosyali_fat(veri, {'sistem': {'kullanicilar': f'ada:0:0:/ev:{tuz}:{ozet}\n'.encode()}})
    nvme = imaj(cekirdek, 'bos-nvme.img', 32 * 2048)
    sata = imaj(cekirdek, 'bos-sata.img', 32 * 2048)
    diskler = {}
    for denetim in (False, True):
        yol = w / ('denetim' if denetim else 'temel')
        yol.mkdir()
        masa = olcum_elf(yol, derleyici, denetim, denetim and gecikme)
        diskler[denetim] = disk_yap(yol, cekirdek, veri, masa)
    oranlar, maliyet = [], []
    with (w / 'sonuc.csv').open('w', encoding='utf-8', newline='') as f:
        csv_yaz = csv.writer(f, lineterminator='\n')
        csv_yaz.writerow(('cift', 'temel_ms', 'denetim_ms', 'cekirdek_ms', 'temel_konak_ms',
                          'denetim_konak_ms', 'fark_yuzde'))
        for i in range(cift):
            degerler = {}
            for denetim in (bool(i % 2), not bool(i % 2)):
                degerler[denetim] = olc(cekirdek, diskler[denetim], nvme, sata)
            temel, _, temel_konak = degerler[False]
            denetim, acilis, denetim_konak = degerler[True]
            fark = denetim - temel
            oran = 100 * fark / acilis
            csv_yaz.writerow((i + 1, temel, denetim, acilis, temel_konak, denetim_konak, oran))
            f.flush()
            fark_metni = f'DALGA53 ACILIS {derleyici} {i+1}: {fark:.3f} ms / {acilis} ms = %{oran:.4f}'
            print(fark_metni, flush=True)
            oranlar.append(oran)
            maliyet.append(fark)
    etki, ms = median(oranlar), median(maliyet)
    print(f'DALGA53 ACILIS MEDYAN {derleyici} cift={cift} {ms:.3f} ms %{etki:.4f}', flush=True)
    assert 0 < etki <= 1, (etki, oranlar)
    bos = w / 'bos-ayar'
    bos.mkdir()
    bos_esp_kos(cekirdek, disk_yap(bos, cekirdek, veri, masa, bos=True), nvme, sata)
    print(f'DALGA53 BOŞ ESP OK {derleyici}, mevcut hesapla yalnız ayar adımları', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('derleyici')
    p.add_argument('dizin', type=Path)
    p.add_argument('--cift', type=int, default=5)
    p.add_argument('--gecikme-mutasyonu', action='store_true')
    a = p.parse_args()
    if not a.dizin.resolve().is_relative_to(Path('build').resolve()) or a.cift < 3:
        p.error('build/ altında en az üç açılış çifti gerekli')
    a.dizin.mkdir(parents=True, exist_ok=False)
    kos(a.dizin.resolve(), a.derleyici, a.cift, a.gecikme_mutasyonu)
