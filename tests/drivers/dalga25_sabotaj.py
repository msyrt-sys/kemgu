"""Bir bozmayı ayrı git çalışma ağacında Dalga 25 kapısına uygula."""
import argparse
from pathlib import Path

from dalga24_sabotaj import Deney, kos

KABUK = 'test/ornekler/kem_os_x86_kabuk.kem'
VFS = 'test/ornekler/kem_os_vfs_ortak.kem'
KAPI = ('make', '-f', 'tests/drivers/Makefile.drivers', 'calistir_dalga25')


def deney(dosya, temiz, bozuk, kapi, hata):
    return Deney(dosya, temiz, bozuk, (*KAPI, 'DALGA25_KAPI=' + kapi), hata)


DENEYLER = {
    'fat': deney('test/ornekler/kem_os_x86_vfs_ortak.kem',
                 'eğer c<268435448 { ver hata("FAT zincir sonu"); }',
                 'eğer c<2 { ver hata("FAT zincir sonu"); }',
                 'fat', r'AssertionError:.*cikis=23'),
    'gecikme': deney(VFS, 'gb::bayt_ekle(out,b,p.bas,p.bayt);',
                     'gb::bayt_ekle(out,gb::bayt_sifir(p.bayt),0,p.bayt);',
                     'gecikme', r"AssertionError: \('cat /merhaba.txt'"),
    'yol': deney(KABUK, 'satir.kod_siniri=1024;', 'satir.kod_siniri=256;',
                 'yol', r'AssertionError:.*iki arguman gerekli'),
    'tasi': deney(VFS, 'ver kd_tasi_hedef(d,ky,dst);', 'ver kd_kopyala(d,ky,dst,doğru);',
                  'tasi', r'AssertionError:.*mv kaynak/veri.txt hedef'),
    'saat': deney('drivers/fs/fat32_dizin.kem', 'değişken ay: tam32=(tarih>>5)&15;',
                  'değişken ay: tam32=(tarih>>5)&3;', 'saat', r'AssertionError:.*saat.txt'),
    'hub': deney('test/ornekler/kem_os_x86_kabuk.kem',
                 'ver kd_hub_diskleri(d,x,xb);',
                 'ver tamam(doğru); // Hub disklerini atla.', 'hub',
                 r'AssertionError:.*cat /diskler/usb1p1/hub.txt'),
    'teker': deney(KABUK, 'ke_kaydir(ke,satir,o.dz*3);', 'ke_kaydir(ke,satir,o.dz*0);',
                   'gecmis', r'AssertionError: \(3,'),
    'ara': deney('drivers/ekran/konsol.kem', 'eğer i==n { ver geri; }',
                 'eğer i==n { ver 0; }', 'gecmis', r'AssertionError:.*konsol ara Sat'),
    'klavye': deney(KABUK, 'klavye_duzen_ayarla(tr,bm_esit(arg,"us"),', 'klavye_duzen_ayarla(tr,yanlış,',
                    'klavye', r'AssertionError:.*echo i'),
    'ekran': deney(KABUK, 'gen=1024; yuk=768;', 'gen=1024; yuk=600;',
                   'ekran', r'AssertionError:.*ekran kip 1024x768'),
    'dns': deney(KABUK, 'değişken kalan: tam64=ag_dns_on_son-ag_us()/1000;',
                 'değişken kalan: tam64=0;', 'dns', r'AssertionError:.*DNS ONBELLEK BOS'),
    'http': deney('test/kullanici/sunucu.kem', 'hs_liste_sirala(s.liste,n)',
                  'hs_liste_sirala(s.liste,0)', 'http', r'AssertionError:.*webbuyuk\.bin|AssertionError:.*d0\.bin'),
    'aktar': Deney(KABUK,
                   'ks_komut(d,p,metin_birlestir("indir ",kalan),x,xb,indeks,h,tr,yanlış,doğru,1)',
                   'ks_komut(d,p,metin_birlestir("indir-yok ",kalan),x,xb,indeks,h,tr,yanlış,doğru,1)',
                   ('make', 'calistir_bm_x86_ag_iki'), r'AssertionError:.*aktar al'),
    'takma': deney(KABUK, 'değişken karsilik: metin=kb_ortam_oku(p.takmalar,ad);',
                   'değişken karsilik: metin="";', 'takma', r'AssertionError:.*gun merhaba'),
    'renk': deney('test/kullanici/duzenle.kem', 'sis_dize(p),alan.renk,1056832);',
                  'sis_dize(p),16711935,1056832);', 'renk', r'AssertionError:.*renkli_kare'),
    'bul': Deney('test/kullanici/bul.kem', 'sinir>0 ve toplam>=sinir', 'sinir>0 ve toplam>sinir',
                 ('env', 'PROGRAM15_TEK=bul', 'make', 'calistir_bm_x86_program15'),
                 r'AssertionError:.*baslat bul --sinir 1'),
}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('deney', choices=tuple(DENEYLER))
    parser.add_argument('gunluk', type=Path)
    secim = parser.parse_args()
    kos(DENEYLER[secim.deney], secim.gunluk.resolve())
