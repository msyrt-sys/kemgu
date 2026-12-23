# Dalga 83 · Süre

## Ölçüm sınırı

Eski tek başına toplam CPU süresi **OLCULEMEDI**. Aynı ikiliyle iki tur koşan tabanın
tek başına alınmış kullanıcı ve sistem CPU kaydı yok. Teslimde bir tam takım hakkı
olduğundan eski takım tekrar çalıştırılmadı. Kapı sürelerinin toplamından CPU kazancı
veya hızlanma oranı çıkarılamaz.

## Tekleme öncesi en uzun on kapı

Görev commit'i 98b05fb7 üzerindeki `tools/kosucu/sureler.tsv` yerel sütunu.
Bu geçmiş sürelerin toplamı 12318.279 sn. Her satır kapının geçen süresi.

| Kapı | sn |
|---|---:|
| `calistir_kem_os_arm_ag` | 417.319 |
| `calistir_bm_x86_dosyalar_bolum_self_gezgin` | 243.114 |
| `calistir_bm_x86_kabuk_tahliye` | 233.450 |
| `calistir_bm_x86_duzenle` | 226.302 |
| `calistir_bm_x86_ekran_fare_bolum_self_ps2` | 225.575 |
| `calistir_bm_x86_uefi_kabuk` | 224.290 |
| `calistir_bm_x86_dosyalar_bolum_c_gezgin` | 219.291 |
| `calistir_bm_x86_klavye16` | 200.183 |
| `calistir_bm_x86_v1_kesinti` | 199.531 |
| `calistir_bm_x86_ekran_fare_bolum_c_ps2` | 196.480 |

## Yeni takım

23 Aralık 2026, 9ec4d33e, ARM64 konak, 10 yerel make işi. Takım kilidini
23.00.20'de aldı. `make -k -j10 --output-sync=target test_tumu_olcum` rc 2 ile
bitti. Zaman raporu 46 dk 17 sn. Önceki dalganın 41 dk 37 sn sonucundan
4 dk 40 sn daha uzun. Derleyici tabanı ve makine yükü farklı.

GNU time tüm make süreç ağacı için 8.207,52 sn kullanıcı ve 1.706,90 sn sistem,
toplam **9.914,42 CPU sn** ölçtü. Bu koşumun geçen süresi sarmalayıcılarla
2.779,62 sn. İzole yeni CPU süresi **OLCULEMEDI**. Açılışta çekişme 6,
ARM paralellikte CPU=1,00 kaydedildi. Takım kilidi diğer tam takımları sıraya
alıyor. Makinenin tüm yükünü yalıtmıyor.

### Yeni en uzun on kapı

`build/zaman.tsv` içinde aynı adlı tarif satırlarının süre toplamı. Son sütun
`build/kosucu/olcum/profil.json` süreç örneklemesinden gelir. Kısa süreçler
iki örnek arasında bitebildiği için yaklaşık CPU değeridir.

| Kapı | Geçen sn | Örneklenen CPU sn |
|---|---:|---:|
| `calistir_cekirdek_onbellek` | 912.322 | 278.30 |
| `calistir_kem_os_arm_ag` | 776.108 | 303.02 |
| `calistir_bm_x86_boru` | 756.007 | 342.56 |
| `calistir_bm_x86_ekran_fare_bolum_ps2` | 456.979 | 160.40 |
| `calistir_bm_x86_uefi_kabuk` | 418.967 | 176.86 |
| `calistir_bm_x86_duzenle` | 389.206 | 113.86 |
| `calistir_bm_x86_klavye16` | 374.771 | 194.15 |
| `calistir_kem_os_pc_matris_mbr` | 364.708 | 146.09 |
| `calistir_bm_x86_dosyalar_bolum_gezgin` | 353.182 | 104.07 |
| `calistir_bm_x86_disk` | 345.749 | 324.20 |

### Örneklenen CPU süresine göre ilk on

| Kapı | CPU sn |
|---|---:|
| `calistir_bm_x86_boru` | 342.56 |
| `calistir_bm_x86_disk` | 324.20 |
| `calistir_kem_os_arm_ag` | 303.02 |
| `calistir_cekirdek_onbellek` | 278.30 |
| `calistir_x86_masaustu_pxe` | 212.03 |
| `calistir_bm_x86_klavye16` | 194.15 |
| `calistir_bm_x86_ps2_irq` | 178.79 |
| `calistir_bm_x86_uefi_kabuk` | 176.86 |
| `calistir_bm_x86_smp_bellek` | 162.60 |
| `calistir_bm_x86_ekran_fare_bolum_ps2` | 160.40 |
