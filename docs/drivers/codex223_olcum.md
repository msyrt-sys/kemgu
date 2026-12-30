# Dalga 223 açılış adımları

Her satır belirtilen simgenin ilk girişinden sonraki sınırın ilk girişine kadar sürer. Son satırın sonu ARM64 için `av_elf_olay`, x86_64 için `kv_olay`. Araya giren kesmeler ve alt çağrılar pencereye dahildir. Bekleme sütunları toplamın içinde yer alır. Süreler tek koşunun gözlemidir. Karar ölçüsü bekleme dışı konuk komutlarıdır.

Aynı sayaçla saklanan taban ELF çiftlerini yeniden açtım. Tabanın erken sürücü denetiminde beklendiği gibi reddedildiğini doğruladıktan sonra bu kayıt için eski ağ ve ses sınırlarını da gösterdim. Tablolar CPU 16, tek sanal işlemci, TCG, 1280×800 ölçümüdür.

## Taban

### ARM64

Heap 3176384 bayt, boş çerçeve 2786.

| Başlangıç | Komut | ms | Bekleme komutu | Bekleme ms |
|---|---:|---:|---:|---:|
| `firmware` | 6 | 36.368 | 0 | 0.000 |
| `_start` | 25718 | 0.238 | 0 | 0.000 |
| `kdl_mmu_kur` | 463012 | 2.467 | 0 | 0.000 |
| `main` | 169789 | 1.309 | 0 | 0.000 |
| `ko_virtio_kur` | 271 | 0.680 | 0 | 0.000 |
| `ab_acilis` | 561883 | 4.200 | 0 | 0.000 |
| `kgic_kur` | 356889 | 0.779 | 0 | 0.000 |
| `ko_fat_kabuk` | 706828 | 6.272 | 0 | 0.000 |
| `av_oturum_baslat` | 155416 | 14.737 | 0 | 0.000 |
| `av_kabuk` | 4739808 | 38.139 | 1142 | 9.359 |
| `av_elf_baslat` | 67914403 | 101.025 | 0 | 0.000 |
| `elf._start` | 1332 | 0.739 | 19 | 0.012 |
| `elf.kullanici_main` | 3506644 | 36.687 | 399 | 0.007 |
| `elf.masa_yurut` | 16927179 | 83.885 | 4522 | 0.049 |
| **Çekirdek girişinden itibaren** | **95529172** | **291.157** | **6082** | **9.427** |

Bekleme dışı 95523090 komut. Aygıt yazılımı dahil süre 327.525 ms.

### x86_64

Heap 3967328 bayt, boş çerçeve 41190.

| Başlangıç | Komut | ms | Bekleme komutu | Bekleme ms |
|---|---:|---:|---:|---:|
| `firmware` | 940269493 | 3557.035 | 0 | 0.000 |
| `uefi_entry` | 283869 | 3.839 | 0 | 0.000 |
| `main` | 564620 | 6.579 | 0 | 0.000 |
| `uefi_bellek_kur_ic` | 2687276 | 26.532 | 0 | 0.000 |
| `uefi_acpi_dok` | 5363540 | 64.824 | 1861701 | 30.051 |
| `ps2_kesme_kur` | 6559 | 2.270 | 0 | 0.000 |
| `ke_kur` | 5051974 | 31.440 | 0 | 0.000 |
| `bd_xsur_ortak` | 16823 | 1.780 | 19 | 0.022 |
| `bd_baglanti_bekle` | 13101072 | 164.304 | 12210027 | 134.861 |
| `bd_usb_diskleri` | 2974628 | 36.721 | 2717927 | 29.965 |
| `kd_bagla_bas` | 3822217 | 38.775 | 1520 | 0.008 |
| `ag_kur` | 1982620 | 16.421 | 90673 | 1.000 |
| `ag_ntp_kur` | 462395 | 2.783 | 95 | 0.001 |
| `kabuk` | 190870 | 8.479 | 95 | 0.001 |
| `kd_acilis_kaydi` | 7213997 | 62.390 | 2642248 | 25.490 |
| `ks_ses_kesfet` | 52773 | 4.838 | 0 | 0.000 |
| `kd_esp_donanim` | 469020 | 1.353 | 0 | 0.000 |
| `ke_kabuk_hazir` | 1197597 | 10.763 | 0 | 0.000 |
| `ks_masa_baslat` | 46737883 | 203.457 | 744476 | 15.891 |
| `kxs_hazirla` | 44231949 | 208.942 | 1815047 | 25.043 |
| `elf._start` | 97 | 0.162 | 0 | 0.000 |
| `elf.kullanici_main` | 3902176 | 36.471 | 0 | 0.000 |
| `elf.masa_yurut` | 21814525 | 121.797 | 0 | 0.000 |
| **Çekirdek girişinden itibaren** | **162128480** | **1054.920** | **22083828** | **262.333** |

Bekleme dışı 140044652 komut. Aygıt yazılımı dahil süre 4611.955 ms.

## Üçüncü tur

### ARM64

Heap 3176384 bayt, boş çerçeve 2786.

| Başlangıç | Komut | ms | Bekleme komutu | Bekleme ms |
|---|---:|---:|---:|---:|
| `firmware` | 6 | 36.506 | 0 | 0.000 |
| `_start` | 25718 | 0.305 | 0 | 0.000 |
| `kdl_mmu_kur` | 463012 | 2.421 | 0 | 0.000 |
| `main` | 169789 | 1.121 | 0 | 0.000 |
| `ko_virtio_kur` | 271 | 0.689 | 0 | 0.000 |
| `ab_acilis` | 561883 | 4.434 | 0 | 0.000 |
| `kgic_kur` | 356889 | 0.718 | 0 | 0.000 |
| `ko_fat_kabuk` | 706828 | 5.966 | 0 | 0.000 |
| `av_oturum_baslat` | 155416 | 14.685 | 0 | 0.000 |
| `av_kabuk` | 4740476 | 43.543 | 1439 | 19.957 |
| `av_elf_baslat` | 15611392 | 35.167 | 0 | 0.000 |
| `elf._start` | 1332 | 0.550 | 19 | 0.012 |
| `elf.kullanici_main` | 3507343 | 35.577 | 418 | 0.008 |
| `elf.masa_yurut` | 16927048 | 83.761 | 4522 | 0.052 |
| **Çekirdek girişinden itibaren** | **43227397** | **228.937** | **6398** | **20.029** |

Bekleme dışı 43220999 komut. Aygıt yazılımı dahil süre 265.443 ms.

### x86_64

Heap 4000160 bayt, boş çerçeve 41189.

| Başlangıç | Komut | ms | Bekleme komutu | Bekleme ms |
|---|---:|---:|---:|---:|
| `firmware` | 939828070 | 3562.353 | 0 | 0.000 |
| `uefi_entry` | 283869 | 3.961 | 0 | 0.000 |
| `main` | 564157 | 6.181 | 0 | 0.000 |
| `uefi_bellek_kur_ic` | 2687582 | 26.998 | 0 | 0.000 |
| `uefi_acpi_dok` | 5272683 | 64.665 | 1859457 | 30.077 |
| `ps2_kesme_kur` | 6216 | 1.145 | 0 | 0.000 |
| `ke_kur` | 5051881 | 32.915 | 0 | 0.000 |
| `bd_xsur_ortak` | 16793 | 1.935 | 19 | 0.026 |
| `bd_baglanti_bekle` | 12752588 | 164.757 | 11861561 | 135.001 |
| `bd_usb_diskleri` | 257185 | 7.073 | 380 | 0.011 |
| `kd_bagla_bas` | 3516227 | 40.410 | 1710 | 0.009 |
| `kabuk` | 181651 | 6.935 | 95 | 0.001 |
| `kd_acilis_kaydi` | 8275296 | 73.269 | 3735339 | 36.401 |
| `kd_esp_donanim` | 468767 | 1.084 | 0 | 0.000 |
| `ke_kabuk_hazir` | 1197757 | 12.488 | 0 | 0.000 |
| `ks_masa_baslat` | 3726644 | 60.833 | 615126 | 16.967 |
| `kxs_hazirla` | 8986728 | 64.432 | 576864 | 7.767 |
| `elf._start` | 97 | 0.162 | 0 | 0.000 |
| `elf.kullanici_main` | 3899906 | 35.087 | 0 | 0.000 |
| `elf.masa_yurut` | 21819993 | 122.339 | 0 | 0.000 |
| **Çekirdek girişinden itibaren** | **78966020** | **726.669** | **18650551** | **226.260** |

Bekleme dışı 60315469 komut. Aygıt yazılımı dahil süre 4289.022 ms.

## Küçük profil

### ARM64

Heap 3176384 bayt, boş çerçeve 2817.

| Başlangıç | Komut | ms | Bekleme komutu | Bekleme ms |
|---|---:|---:|---:|---:|
| `firmware` | 6 | 31.291 | 0 | 0.000 |
| `_start` | 25718 | 0.239 | 0 | 0.000 |
| `kdl_mmu_kur` | 463012 | 2.372 | 0 | 0.000 |
| `main` | 169789 | 1.331 | 0 | 0.000 |
| `ko_virtio_kur` | 271 | 0.683 | 0 | 0.000 |
| `ab_acilis` | 561883 | 4.324 | 0 | 0.000 |
| `kgic_kur` | 356889 | 0.717 | 0 | 0.000 |
| `ko_fat_kabuk` | 706828 | 6.035 | 0 | 0.000 |
| `av_oturum_baslat` | 155416 | 14.830 | 0 | 0.000 |
| `av_kabuk` | 4738657 | 38.243 | 679 | 8.544 |
| `av_elf_baslat` | 14338881 | 33.500 | 0 | 0.000 |
| `elf._start` | 1361 | 0.566 | 19 | 0.014 |
| `elf.kullanici_main` | 3808459 | 40.033 | 399 | 0.007 |
| `elf.masa_yurut` | 18231214 | 78.052 | 4560 | 0.050 |
| **Çekirdek girişinden itibaren** | **43558378** | **220.925** | **5657** | **8.615** |

Bekleme dışı 43552721 komut. Aygıt yazılımı dahil süre 252.216 ms.

### x86_64

Heap 4000160 bayt, boş çerçeve 41238.

| Başlangıç | Komut | ms | Bekleme komutu | Bekleme ms |
|---|---:|---:|---:|---:|
| `firmware` | 940834148 | 3555.403 | 0 | 0.000 |
| `uefi_entry` | 283869 | 3.952 | 0 | 0.000 |
| `main` | 564647 | 8.305 | 0 | 0.000 |
| `uefi_bellek_kur_ic` | 2686276 | 24.938 | 0 | 0.000 |
| `uefi_acpi_dok` | 5365418 | 64.354 | 1862883 | 30.039 |
| `ps2_kesme_kur` | 6167 | 2.258 | 0 | 0.000 |
| `ke_kur` | 5051902 | 31.677 | 0 | 0.000 |
| `bd_xsur_ortak` | 16793 | 1.757 | 19 | 0.022 |
| `bd_baglanti_bekle` | 13043120 | 164.901 | 12151785 | 134.875 |
| `bd_usb_diskleri` | 257183 | 6.793 | 380 | 0.010 |
| `kd_bagla_bas` | 3510892 | 39.398 | 1710 | 0.009 |
| `kabuk` | 180281 | 7.515 | 95 | 0.001 |
| `kd_acilis_kaydi` | 6705244 | 58.159 | 2225278 | 21.474 |
| `kd_esp_donanim` | 468767 | 1.146 | 0 | 0.000 |
| `ke_kabuk_hazir` | 1197755 | 12.532 | 0 | 0.000 |
| `ks_masa_baslat` | 3344348 | 54.081 | 401368 | 7.413 |
| `kxs_hazirla` | 8141889 | 54.420 | 341102 | 4.197 |
| `elf._start` | 137 | 0.195 | 0 | 0.000 |
| `elf.kullanici_main` | 4471411 | 41.365 | 0 | 0.000 |
| `elf.masa_yurut` | 23604640 | 126.533 | 0 | 0.000 |
| **Çekirdek girişinden itibaren** | **78900739** | **704.279** | **16984620** | **198.040** |

Bekleme dışı 61916119 komut. Aygıt yazılımı dahil süre 4259.682 ms.
