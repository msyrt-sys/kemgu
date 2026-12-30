# Dalga 223 · ELF simgeleri

Her ELF için boyutu bildirilen en büyük 20 kod simgesi. Aynı adres bir kez sayılır. Eş gövde hesabı bağlanmış makine kodu baytlarını karşılaştırır.

## Taban

### ARM64 çekirdek

Dosya 2191216 bayt. PT_LOAD dosya toplamı 1944638, bellekte 1995382. Ayrı adresli eş işlev gövdelerinde fazladan 80 bayt.

| Bayt | Simge |
|---:|---|
| 49236 | `stdlib.kripto.egri25519.ed_tablo` |
| 19528 | `main` |
| 11676 | `av_elf_tcp` |
| 11440 | `av_tek_komut` |
| 11396 | `av_ag_baglan` |
| 10848 | `drivers.ekran.jpeg.jpeg_coz` |
| 10812 | `gizli_yokla` |
| 10184 | `atls_kapat` |
| 10124 | `drivers.uygulama.ozet.ozet_md5` |
| 9616 | `drivers.kripto.p256.p256_alan` |
| 8560 | `av_ping` |
| 8480 | `av_ag_dns` |
| 7984 | `stdlib.kripto.egri25519.ed25519_dogrula` |
| 7960 | `stdlib.regex.rx_ekle` |
| 7900 | `atls_yaz` |
| 7900 | `atls_oku` |
| 7692 | `av_kabuk` |
| 7528 | `kasm_testi` |
| 7360 | `gizli_udp` |
| 7324 | `av_http_sunucu_yurut` |

### x86_64 çekirdek

Dosya 3176392 bayt. PT_LOAD dosya toplamı 2974747, bellekte 33136467. Ayrı adresli eş işlev gövdelerinde fazladan 672 bayt.

| Bayt | Simge |
|---:|---|
| 47704 | `stdlib.kripto.egri25519.ed_tablo` |
| 45479 | `kabuk` |
| 24685 | `kb_tek_komut` |
| 23076 | `kd_sifre_veri_bagla` |
| 18887 | `drivers.usb.xhci_cekirdek.xhci_adim` |
| 18045 | `kd_kur_aktar` |
| 17816 | `bd_sabit_bul` |
| 16772 | `kd_kur_tohum_sec` |
| 15804 | `bd_yeni_sinirli` |
| 13709 | `kd_panik_esp` |
| 13645 | `kd_usb_cikar` |
| 13497 | `ks_elf_ham_aktar` |
| 13049 | `ks_olay` |
| 12279 | `ks_aday` |
| 11966 | `kd_iso_aygit` |
| 11846 | `kb_calistir` |
| 11801 | `kd_ramdisk_dosya` |
| 11252 | `stdlib.kripto.egri25519.ed25519_dogrula` |
| 10692 | `ag_dns_tcp_isle` |
| 10691 | `kd_ag_ram` |

### ARM64 masaüstü

Dosya 1372392 bayt. PT_LOAD dosya toplamı 1308072, bellekte 1308172. Ayrı adresli eş işlev gövdelerinde fazladan 268 bayt.

| Bayt | Simge |
|---:|---|
| 292624 | `masa_yurut` |
| 45428 | `masa_uygulama_bolge` |
| 42160 | `masa_uygulama_ac` |
| 29004 | `term_gorunum` |
| 28344 | `masa_arka_ciz` |
| 24904 | `term_kur` |
| 24460 | `web_sayfa_oku` |
| 22344 | `term_duzen_bolge` |
| 21132 | `test.kullanici.tarayici.yerlesim.akis` |
| 20764 | `masa_genel_arama_ac` |
| 18020 | `drivers.ekran.jpeg.jpeg_coz` |
| 17192 | `test.kullanici.tarayici.okuma.oku_ayrinti` |
| 16936 | `kullanici_main` |
| 14436 | `test.kullanici.tarayici.yerlesim.planla` |
| 13512 | `term_yeni` |
| 11008 | `masa_erisim_uygula` |
| 10968 | `masa_arac_fare` |
| 10048 | `masa_belge_onay` |
| 9712 | `test.kullanici.tarayici.html.cozum` |
| 9672 | `web_ciz_icerik` |

### x86_64 masaüstü

Dosya 1547376 bayt. PT_LOAD dosya toplamı 1502761, bellekte 1502861. Ayrı adresli eş işlev gövdelerinde fazladan 297 bayt.

| Bayt | Simge |
|---:|---|
| 284827 | `masa_yurut` |
| 71062 | `masa_uygulama_bolge` |
| 47412 | `masa_uygulama_ac` |
| 46527 | `masa_arka_ciz` |
| 44787 | `term_gorunum` |
| 39267 | `term_kur` |
| 34639 | `term_duzen_bolge` |
| 28989 | `web_sayfa_oku` |
| 25137 | `test.kullanici.tarayici.yerlesim.akis` |
| 22939 | `term_yeni` |
| 22865 | `kullanici_main` |
| 19578 | `drivers.ekran.jpeg.jpeg_coz` |
| 19570 | `kdl.al.y119` |
| 19287 | `test.kullanici.tarayici.okuma.oku_ayrinti` |
| 19248 | `masa_genel_arama_ac` |
| 16117 | `test.kullanici.tarayici.yerlesim.planla` |
| 13290 | `masa_menu_ciz` |
| 12490 | `masa_arac_fare` |
| 11671 | `masa_erisim_uygula` |
| 11542 | `web_ciz_icerik` |

## Üçüncü tur

### ARM64 çekirdek

Dosya 2191216 bayt. PT_LOAD dosya toplamı 1944638, bellekte 1995382. Ayrı adresli eş işlev gövdelerinde fazladan 80 bayt.

| Bayt | Simge |
|---:|---|
| 49236 | `stdlib.kripto.egri25519.ed_tablo` |
| 19528 | `main` |
| 11676 | `av_elf_tcp` |
| 11440 | `av_tek_komut` |
| 11396 | `av_ag_baglan` |
| 10848 | `drivers.ekran.jpeg.jpeg_coz` |
| 10812 | `gizli_yokla` |
| 10184 | `atls_kapat` |
| 10124 | `drivers.uygulama.ozet.ozet_md5` |
| 9616 | `drivers.kripto.p256.p256_alan` |
| 8560 | `av_ping` |
| 8480 | `av_ag_dns` |
| 7984 | `stdlib.kripto.egri25519.ed25519_dogrula` |
| 7960 | `stdlib.regex.rx_ekle` |
| 7900 | `atls_yaz` |
| 7900 | `atls_oku` |
| 7692 | `av_kabuk` |
| 7528 | `kasm_testi` |
| 7360 | `gizli_udp` |
| 7324 | `av_http_sunucu_yurut` |

### x86_64 çekirdek

Dosya 3184664 bayt. PT_LOAD dosya toplamı 2977099, bellekte 33138819. Ayrı adresli eş işlev gövdelerinde fazladan 672 bayt.

| Bayt | Simge |
|---:|---|
| 47704 | `stdlib.kripto.egri25519.ed_tablo` |
| 45751 | `kabuk` |
| 24685 | `kb_tek_komut` |
| 23076 | `kd_sifre_veri_bagla` |
| 19267 | `drivers.usb.xhci_cekirdek.xhci_adim` |
| 18045 | `kd_kur_aktar` |
| 17816 | `bd_sabit_bul` |
| 16772 | `kd_kur_tohum_sec` |
| 15804 | `bd_yeni_sinirli` |
| 13709 | `kd_panik_esp` |
| 13645 | `kd_usb_cikar` |
| 13497 | `ks_elf_ham_aktar` |
| 13049 | `ks_olay` |
| 12279 | `ks_aday` |
| 11966 | `kd_iso_aygit` |
| 11846 | `kb_calistir` |
| 11801 | `kd_ramdisk_dosya` |
| 11252 | `stdlib.kripto.egri25519.ed25519_dogrula` |
| 10692 | `ag_dns_tcp_isle` |
| 10691 | `kd_ag_ram` |

### ARM64 masaüstü

Dosya 1372392 bayt. PT_LOAD dosya toplamı 1308072, bellekte 1308172. Ayrı adresli eş işlev gövdelerinde fazladan 268 bayt.

| Bayt | Simge |
|---:|---|
| 292624 | `masa_yurut` |
| 45428 | `masa_uygulama_bolge` |
| 42160 | `masa_uygulama_ac` |
| 29004 | `term_gorunum` |
| 28344 | `masa_arka_ciz` |
| 24904 | `term_kur` |
| 24460 | `web_sayfa_oku` |
| 22344 | `term_duzen_bolge` |
| 21132 | `test.kullanici.tarayici.yerlesim.akis` |
| 20764 | `masa_genel_arama_ac` |
| 18020 | `drivers.ekran.jpeg.jpeg_coz` |
| 17192 | `test.kullanici.tarayici.okuma.oku_ayrinti` |
| 16936 | `kullanici_main` |
| 14436 | `test.kullanici.tarayici.yerlesim.planla` |
| 13512 | `term_yeni` |
| 11008 | `masa_erisim_uygula` |
| 10968 | `masa_arac_fare` |
| 10048 | `masa_belge_onay` |
| 9712 | `test.kullanici.tarayici.html.cozum` |
| 9672 | `web_ciz_icerik` |

### x86_64 masaüstü

Dosya 1547376 bayt. PT_LOAD dosya toplamı 1502761, bellekte 1502861. Ayrı adresli eş işlev gövdelerinde fazladan 297 bayt.

| Bayt | Simge |
|---:|---|
| 284827 | `masa_yurut` |
| 71062 | `masa_uygulama_bolge` |
| 47412 | `masa_uygulama_ac` |
| 46527 | `masa_arka_ciz` |
| 44787 | `term_gorunum` |
| 39267 | `term_kur` |
| 34639 | `term_duzen_bolge` |
| 28989 | `web_sayfa_oku` |
| 25137 | `test.kullanici.tarayici.yerlesim.akis` |
| 22939 | `term_yeni` |
| 22865 | `kullanici_main` |
| 19578 | `drivers.ekran.jpeg.jpeg_coz` |
| 19570 | `kdl.al.y119` |
| 19287 | `test.kullanici.tarayici.okuma.oku_ayrinti` |
| 19248 | `masa_genel_arama_ac` |
| 16117 | `test.kullanici.tarayici.yerlesim.planla` |
| 13290 | `masa_menu_ciz` |
| 12490 | `masa_arac_fare` |
| 11671 | `masa_erisim_uygula` |
| 11542 | `web_ciz_icerik` |

## Küçük profil

### ARM64 çekirdek

Dosya 2092912 bayt. PT_LOAD dosya toplamı 1930302, bellekte 1981046. Ayrı adresli eş işlev gövdelerinde fazladan 0 bayt.

| Bayt | Simge |
|---:|---|
| 49236 | `stdlib.kripto.egri25519.ed_tablo` |
| 19528 | `main` |
| 11676 | `av_elf_tcp` |
| 11440 | `av_tek_komut` |
| 11396 | `av_ag_baglan` |
| 10848 | `drivers.ekran.jpeg.jpeg_coz` |
| 10812 | `gizli_yokla` |
| 10184 | `atls_kapat` |
| 10124 | `drivers.uygulama.ozet.ozet_md5` |
| 9616 | `drivers.kripto.p256.p256_alan` |
| 8560 | `av_ping` |
| 8480 | `av_ag_dns` |
| 7984 | `stdlib.kripto.egri25519.ed25519_dogrula` |
| 7960 | `stdlib.regex.rx_ekle` |
| 7900 | `atls_yaz` |
| 7900 | `atls_oku` |
| 7692 | `av_kabuk` |
| 7528 | `kasm_testi` |
| 7360 | `gizli_udp` |
| 7324 | `av_http_sunucu_yurut` |

### x86_64 çekirdek

Dosya 2916632 bayt. PT_LOAD dosya toplamı 2777333, bellekte 32939069. Ayrı adresli eş işlev gövdelerinde fazladan 0 bayt.

| Bayt | Simge |
|---:|---|
| 47704 | `stdlib.kripto.egri25519.ed_tablo` |
| 45751 | `kabuk` |
| 24685 | `kb_tek_komut` |
| 23076 | `kd_sifre_veri_bagla` |
| 19267 | `drivers.usb.xhci_cekirdek.xhci_adim` |
| 18045 | `kd_kur_aktar` |
| 17816 | `bd_sabit_bul` |
| 16772 | `kd_kur_tohum_sec` |
| 15804 | `bd_yeni_sinirli` |
| 13709 | `kd_panik_esp` |
| 13645 | `kd_usb_cikar` |
| 13497 | `ks_elf_ham_aktar` |
| 13049 | `ks_olay` |
| 12279 | `ks_aday` |
| 11966 | `kd_iso_aygit` |
| 11846 | `kb_calistir` |
| 11801 | `kd_ramdisk_dosya` |
| 11252 | `stdlib.kripto.egri25519.ed25519_dogrula` |
| 10692 | `ag_dns_tcp_isle` |
| 10691 | `kd_ag_ram` |

### ARM64 masaüstü

Dosya 1260896 bayt. PT_LOAD dosya toplamı 1180976, bellekte 1181076. Ayrı adresli eş işlev gövdelerinde fazladan 0 bayt.

| Bayt | Simge |
|---:|---|
| 299596 | `masa_yurut` |
| 44216 | `masa_uygulama_bolge` |
| 37352 | `masa_uygulama_ac` |
| 32804 | `term_kur` |
| 26188 | `term_gorunum` |
| 25156 | `masa_arka_ciz` |
| 21860 | `term_duzen_bolge` |
| 20976 | `masa_genel_arama_ac` |
| 17000 | `test.kullanici.tarayici.yerlesim.akis` |
| 16904 | `drivers.ekran.jpeg.jpeg_coz` |
| 16596 | `web_sayfa_oku` |
| 14012 | `kullanici_main` |
| 13656 | `term_yeni` |
| 12464 | `test.kullanici.tarayici.okuma.oku_ayrinti` |
| 10556 | `masa_arac_fare` |
| 10508 | `test.kullanici.tarayici.yerlesim.planla` |
| 10392 | `masa_erisim_uygula` |
| 10028 | `masa_belge_onay` |
| 9616 | `kdl.al.y119` |
| 8564 | `kdl.ekle.y118` |

### x86_64 masaüstü

Dosya 1409408 bayt. PT_LOAD dosya toplamı 1356749, bellekte 1356849. Ayrı adresli eş işlev gövdelerinde fazladan 0 bayt.

| Bayt | Simge |
|---:|---|
| 288419 | `masa_yurut` |
| 70191 | `masa_uygulama_bolge` |
| 44967 | `term_kur` |
| 44546 | `masa_uygulama_ac` |
| 41736 | `masa_arka_ciz` |
| 40163 | `term_gorunum` |
| 34317 | `term_duzen_bolge` |
| 22887 | `term_yeni` |
| 20627 | `web_sayfa_oku` |
| 20330 | `test.kullanici.tarayici.yerlesim.akis` |
| 20019 | `kullanici_main` |
| 19570 | `kdl.al.y119` |
| 19224 | `masa_genel_arama_ac` |
| 18445 | `drivers.ekran.jpeg.jpeg_coz` |
| 15701 | `test.kullanici.tarayici.okuma.oku_ayrinti` |
| 12421 | `masa_menu_ciz` |
| 12256 | `masa_erisim_uygula` |
| 12012 | `masa_arac_fare` |
| 12008 | `test.kullanici.tarayici.yerlesim.planla` |
| 11058 | `kdl.ekle.y118` |
