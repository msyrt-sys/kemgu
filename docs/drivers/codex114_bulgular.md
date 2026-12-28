| Kapı | Önce CPU / duvar (sn) | Devam koşusu CPU / duvar (sn) | Değişiklik |
|---|---:|---:|---|
| 1. `calistir_bm_x86_boru` | 740,315 / 884,004 | 324,482 / 437,735 | Üç boru senaryosu tek açılışta. İlk sütun soğuk, ikinci sütun sıcak. |
| 2. `calistir_kem_os_arm_ag` | 495,717 / 628,296 | 289,685 / 399,405 | EL0 bitişini WFI ile bekleme. Ağ kapısı ortak çekirdeğin ilk üreticisi. |
| 8. `calistir_bm_x86_smp_kilit` | 339,754 / 170,783 | 22,488 / 21,780 | AP alanı ve hazır işaretleri beklenirken HLT. Çekişmeye duyarlı. |
| 39. `calistir_arm_surucu_ssh` | 102,221 / 111,653 | 57,569 / 63,230 | Parite çekirdeği aynı nesneyi kullandı. Üç imaj da yeniden bağlandı. |

## Devam ölçümü ve %50 hedefi

[Devam koşusu](codex114_devam.tsv) yalnız değişen dört kapıyı içerir. Önceki [40 kapı ölçümü](codex114_sonra.tsv) 5486,221 CPU sn, [dalga tabanı](codex114_dokum.tsv) 6157,758 CPU sn. Doğrudan ölçülmüş düşüş %10,91. **Aşağıdaki aşama hesabıyla tahmin %18,96.** İlk 40 yeniden koşulmadı. Özellikle boruda sıcak ELF ve çekirdek isabetlerini yeni kodun kazancı saymadım.

| Aynı işi kapsayan alt süreçler | Önce CPU sn | Devam CPU sn |
|---|---:|---:|
| Boş bekleme, x86 kilit, 4 ve 8 vCPU QEMU | 335,803 | 18,522 |
| Boş bekleme, ARM ağ içindeki 404 D52/D53 konuğu | 230,928 | 100,824 |
| Tekrar derleme, paritede aynı çekirdeğin clang çağrısı | 35,833 | 0,000 |
| Tekrar açılış, borunun ilk üç senaryosunun QEMU toplamı | 23,781 | 11,076 |

- Değerler tarifin wait4 kaydındaki alt süreçlerden. 1'de ilk üç QEMU yerine ilki, 2'de ilk altı konuktan sonraki 404 QEMU, 8'de iki QEMU, 39'da IR ve bayrak özeti `368b6c6874…` olan clang seçildi. 39'da diğer iki clang çalıştı. Toplamı yuvarlamadan önce fark 495,925 sn. Diğer maliyetleri sabit tutunca 5486,221 − 495,925 = **4990,296 CPU sn**, hedefin 1911,417 sn üstünde. Yeni özet ve ara denetimlerin konak maliyeti ile konak yükündeki değişim bu tahmini etkiler.
- Kilit süresi başlangıçtaki tüm işlemcilerin yarışına ve konak zamanlamasına duyarlı. Dört işlemcili QEMU 7,940 → 9,563 sn, sekiz işlemcili 327,863 → 8,959 sn. Bu farkın tamamı HLT'ye bağlanamaz. Kilit kazancı sıfır alınırsa aynı hesap **%13,81** verir. ARM'de de önceki sıcak örnekte bu 404 konuğun maliyeti 136,506 sn idi.
- **Sınır** — Bu dört satırdaki 626,346 sn'nin tamamı silinse bile 4859,875 sn kalır, düşüş en çok **%21,08** olur. Gerçekte konuklar iş de yapıyor. Dört kapının tamamı bedava olsa dahi kalan 36 kapı 3808,214 sn tutuyor, azalma en çok %38,16. %50 için o 36 kapıdan da en az 729,335 sn gerekir. Bu sınırlar önceki diğer ölçümler sabitken geçerli. 400 MCS turu, ayrı matris hücreleri, temiz başlangıç ve kesinti tekrarları kaldı. Son tablodaki 14 yinelenen çekirdek IR'ının 13'ü önbellek sınamasına ait. Onları paylaşmak sınamanın kendisini ortadan kaldırır.

### Kapsam ve kırmızı denemeler

- **Ağ ve parite** — POSIX takım kipinde `build/cekirdek_onbellek/arm` içinde anahtar başına kilit var. İki yol da KEMGU, süzgeç, simge taraması, bölüm yönlendirmesi, bağlama ve imajı kendisi çalıştırıyor. Yardım ve kılavuz verisi özete giriyor. Bilinmeyen assembler girdisinde paylaşım kapanıyor. WFI yalnız periyodik kesme açıkken kullanılıyor. Beş saniyelik konuk sınırı aynı. 410/410 ve 3/3 açılış, ARM56'da 123 program ve 4 hedef + 15 biçim reddi, paritede ZIP CRC hatası ve SSH'de değişen anahtar reddi korundu.
- **Önbellek sabotajı** — Yalıtılmış kopyada nesnenin son baytını tersleyince ağ ve parite girişleri ayrı ayrı `Bozuk ARM deney nesnesi cekirdek.ll` verdi. Yeni `ortak_dene` hem ağ → parite hem ters yönde gerçek clang çağrılarını sayıyor. Kaynak ve iki gömülü veri dosyasının her birindeki tek bayt değişimi yeniden derletti. Başka kaydın nesnesi kendi damgasıyla taşınsa da reddedildi. ARM token konuğunda yalnız UART çıkış kodunu bir artırınca `ARM TOKEN SON` ardından 1 geldi, `ornek.kem çıkış kodu` denetimi kırmızı oldu.
- **Boru** — 12 → 10 açılış. `dolu`, `zincir`, `yon` için komutlar, her bağlama ve dizin seçimi, üç ayrı temiz fsck, NVMe/SATA özetleri korundu. İlk iki ara noktada sync, ESP, tüm BIN girdileri, çalışma dizini, boş RAM dizini ve boş süreç çerçevesi sayısı denetleniyor. Zincirin sonuc.txt dosyası ayrı isimde, yönlendirme yalnız n.txt yazıyor. İkisi de S5 sonrasında yeniden okundu. PID 1, betik kalıcılığı ve farklı diskler ayrı açıldı. İlk komuttan sonra `yaz /ram/kalinti bir` eklenince `ls /ram` ikinci senaryoya geçişi durdurdu. Yedi metin aracı, 78 D55–57 programı ve son beş ret korundu.
- **x86 kilit** — Bilet alınmışken yeni uyku yok. Ortak yarış her işlemcide 8192, toplam işlemci başına bir milyon. Dört ve sekiz işlemcide 4000003 ve 8000003 son bilet doğrulandı. Son rapordan önce konuk sayacı bir azaltıldı. Dört işlemcide seri ve QMP aynı 3999999 değerini vermesine rağmen kâhin 4000000 beklediği için kırmızı oldu.
- **Önceki toplu ELF yolu** — Ayrı önbellek kopyasındaki ELF imzalarının ilk baytını sıfırladım. 1, 4–7, 10, 11, 13–20, 22–24, 29, 30, 32–34, 36, 37, 40, 47, 54, 57, 64, 65, 70 ve 74 numaralı 33 tarifin her birinde `ELF denetimi: ET_EXEC, makine, giriş veya başlık boyutu geçersiz` ile hata alındı. 64'te yalnız değişen süreç tarifi çalıştı, 37'de tekli denetim yakaladı. İkinci ELF'te bozuk başlık ve yabancı simge deneyi de geçti.
- **Önceki küçük ARM konukları** — Altı ayrı derlenebilir bozma QEMU'da ilgili savı düşürdü. 35'te UART bilet toplamı bir eksik, 73'te diskte ARM yerine ilk baytı farklı veri, 76'da XOR 85 yerine 84, 77'de TLB imzası 190013 yerine 190012, 78'de bağ ayırma nesli bir fazla, 84'te son boş çerçeve bir eksik. Önceki 21, 26, 53 ve 90'ın görev belleği ve Dalga 101 bozma kanıtları [ilerlemede](codex114_ilerleme.md). Bilgi amaçlı KVM dalgalanması zorunlu TCG başarılarına eklenmedi.

## İlk ölçüm serisi

| Kapı | Önce CPU / duvar (sn) | Sonra CPU / duvar (sn) | Ne değişti |
|---|---:|---:|---|
| **İlk 40 toplamı** | **6157,758 / 9025,972** | **5486,221 / 8364,197** | **CPU %10,91 azaldı** |
| 1. `calistir_bm_x86_boru` | 611,544 / 789,816 | 740,315 / 884,004 | Soğuk kullanıcı ELF derlemesi tek süreçte |
| 2. `calistir_kem_os_arm_ag` | 397,889 / 531,441 | 495,717 / 628,296 | D52/D53 küçük çekirdek ve geçici nesne deposu |
| 3. `calistir_cekirdek_onbellek` | 357,934 / 407,821 | 94,360 / 118,362 | UEFI anahtar deneyi -O0, yeni sabotajlar |
| 4. `calistir_bm_x86_duzenle` | 101,549 / 238,542 | 103,205 / 229,116 | Toplu ELF denetimi |
| 5. `calistir_kem_os_pc_matris_gpt` | 138,837 / 225,703 | 142,555 / 213,005 | Toplu ELF denetimi |
| 6. `calistir_kem_os_pc_matris_mbr` | 148,985 / 298,457 | 146,210 / 223,174 | Toplu ELF denetimi |
| 7. `calistir_bm_x86_ekran_fare_bolum_ps2` | 148,384 / 352,289 | 123,435 / 281,027 | İki masaüstü tek açılışta, toplu ELF |
| 8. `calistir_bm_x86_smp_kilit` | 343,728 / 174,264 | 339,754 / 170,783 | Son AP bitişini HLT ile bekleme |
| 9. `calistir_bm_x86_uefi_kabuk` | 189,475 / 314,155 | 155,555 / 222,457 | Tarif korundu |
| 10. `calistir_bm_x86_ramdisk` | 103,139 / 166,092 | 68,394 / 243,295 | Toplu ELF denetimi |
| 11. `calistir_x86_pc_genis` | 101,672 / 172,095 | 55,837 / 69,136 | Toplu ELF denetimi |
| 12. `calistir_bm_x86_ps2_irq` | 200,106 / 369,587 | 194,134 / 292,464 | Tarif korundu |
| 13. `calistir_bm_x86_kabuk_tahliye` | 198,038 / 282,752 | 143,639 / 227,152 | Toplu ELF denetimi |
| 14. `calistir_bm_x86_surec` | 144,685 / 247,670 | 104,535 / 223,195 | Toplu ELF denetimi |
| 15. `calistir_bm_x86_v1_kesinti` | 151,796 / 314,598 | 101,147 / 212,594 | Toplu ELF denetimi |
| 16. `calistir_bm_x86_dosyalar_bolum_gezgin` | 139,521 / 291,749 | 90,024 / 200,087 | Toplu ELF denetimi |
| 17. `calistir_bm_x86_cok_surec_arka` | 171,875 / 242,408 | 131,606 / 168,275 | Toplu ELF denetimi |
| 18. `calistir_bm_x86_cok_surec_hesap` | 145,835 / 205,401 | 116,692 / 133,730 | Toplu ELF denetimi |
| 19. `calistir_bm_x86_cok_surec_cocuk_bolum_1` | 134,637 / 234,944 | 106,322 / 151,329 | Toplu ELF denetimi |
| 20. `calistir_bm_x86_cok_surec_cocuk_bolum_6` | 131,609 / 217,564 | 101,158 / 152,315 | Toplu ELF denetimi |
| 21. `calistir_bm_arm_es101` | 162,133 / 211,622 | 86,209 / 89,124 | Ortak IR küçültme, gerçek başlangıç nesneleri |
| 22. `calistir_bm_x86_kaynak_cocuk_bolum_1` | 135,078 / 205,230 | 112,388 / 145,539 | Toplu ELF denetimi |
| 23. `calistir_bm_x86_ekran_fare_bolum_usb` | 114,196 / 265,444 | 91,988 / 190,648 | Toplu ELF denetimi |
| 24. `calistir_bm_x86_kaynak_cocuk_bolum_6` | 135,863 / 194,932 | 125,387 / 147,915 | Toplu ELF denetimi |
| 25. `calistir_ortak_kur` | 155,241 / 189,595 | 160,325 / 175,634 | Tarif korundu |
| 26. `calistir_bm_x86_es101` | 65,754 / 82,236 | 60,691 / 66,786 | Ortak IR küçültme, gerçek başlangıç nesneleri |
| 27. `calistir_x86_masaustu_pxe` | 189,166 / 136,775 | 156,127 / 910,147 | Tarif korundu |
| 28. `calistir_arm_mcs_ilerleme` | 259,856 / 313,316 | 165,296 / 180,834 | Tarif korundu |
| 29. `calistir_bm_x86_dosyalar_bolum_gezgin_salt` | 121,559 / 167,670 | 120,363 / 162,884 | Toplu ELF denetimi |
| 30. `calistir_bm_x86_kaynak_editor_bolum_6` | 101,988 / 148,047 | 100,788 / 139,102 | Toplu ELF denetimi |
| 31. `calistir_asan_denetim` | 72,034 / 92,571 | 152,217 / 186,327 | Tarif korundu |
| 32. `calistir_bm_x86_v1_tam_bolum_1` | 60,486 / 130,947 | 95,254 / 171,887 | Toplu ELF denetimi |
| 33. `calistir_bm_x86_kaynak_editor_bolum_1` | 70,888 / 112,411 | 78,301 / 109,765 | Toplu ELF denetimi |
| 34. `calistir_bm_x86_v1_tam_bolum_6` | 63,735 / 137,283 | 90,803 / 159,900 | Toplu ELF denetimi |
| 35. `calistir_arm_smp_kilit` | 84,782 / 82,685 | 11,571 / 12,257 | Küçük konuk IR’si, -O2 |
| 36. `calistir_x86_acilis_kaydi` | 45,597 / 58,392 | 43,144 / 57,929 | Toplu ELF denetimi |
| 37. `calistir_bm_x86_belge15` | 101,474 / 169,789 | 83,638 / 141,451 | Belge kâhini ELF’leri tek tek doğrular |
| 38. `calistir_arm_girdi89` | 45,581 / 93,804 | 48,163 / 96,076 | Tarif korundu |
| 39. `calistir_arm_surucu_ssh` | 69,784 / 79,368 | 102,221 / 111,653 | Tarif korundu |
| 40. `calistir_bm_x86_saglamlik` | 41,325 / 76,507 | 46,753 / 64,543 | Toplu ELF denetimi |
| 47. `calistir_bm_x86_smp_paralel` | 62,620 / 69,081 | 77,031 / 87,843 | Toplu ELF denetimi |
| 53. `calistir_bm_arm_gorev_bellek` | 106,971 / 157,521 | 59,599 / 69,653 | Ortak IR küçültme |
| 54. `calistir_bm_x86_disk_hata` | 66,451 / 106,095 | 50,353 / 69,176 | Toplu ELF denetimi |
| 57. `calistir_bm_x86_klavye16` | 209,519 / 297,607 | 204,880 / 246,200 | Toplu ELF denetimi |
| 64. `calistir_bm_x86_smp_ap` | 27,910 / 33,965 | 26,343 / 31,283 | Toplu ELF denetimi |
| 65. `calistir_bm_x86_program15` | 48,563 / 80,846 | 38,751 / 48,054 | Toplu ELF denetimi |
| 70. `calistir_bm_x86_pci16` | 50,343 / 73,404 | 38,038 / 45,326 | Toplu ELF denetimi |
| 73. `calistir_arm_smp_surec` | 37,903 / 50,491 | 8,863 / 9,196 | Küçük konuk IR’si, -O2 |
| 74. `calistir_bm_x86_acilis_suresi` | 49,037 / 75,713 | 22,568 / 41,650 | Toplu ELF denetimi |
| 76. `calistir_arm_fat32` | 47,922 / 62,244 | 8,678 / 9,674 | Küçük konuk IR’si, -O2 |
| 77. `calistir_arm_smp_tlb` | 41,105 / 53,309 | 10,691 / 11,924 | Küçük konuk IR’si, -O2 |
| 78. `calistir_arm_bag_nesli` | 42,266 / 55,068 | 6,562 / 7,702 | Küçük konuk IR’si, -O2 |
| 84. `calistir_arm_smp_bellek` | 48,830 / 59,057 | 13,145 / 11,118 | Küçük konuk IR’si, -O2 |
| 90. `calistir_bm_x86_gorev_bellek` | 37,154 / 50,785 | 26,833 / 31,139 | Ortak IR küçültme |

## H5 ve H6 kabul kanıtı

İlk kırk hedefin sırası sabit. Alttaki sıra numaraları 41–100 içinden iki kez ölçülen ek hedeflerdir. Duvar sütununun toplamı paralel tarif sürelerinin toplamıdır. Makinede geçen süre değildir. Örneğin PXE'nin alt tarifleri arasında başka kapılar için bekleme de vardır. Tam takım koşulmadı. İki sütun da yerel makinenin tekil ölçümleridir. Ortak makine yükü değiştiği için farkın tamamını koda yükleyemeyiz.

- CPU farkı 671,537 sn. Yarıya inmek için 2407,342 sn daha gerekiyor. Son ölçümün QEMU payı 3632,962 sn (%66,2). Geri kalan bütün işi sıfırlamak bile 3078,879 sn hedefine yetmez. Başlangıç, kesinti, yarış ve bağımsız disk durumunu sınayan tekrarları korudum.
- clang ve opt toplamı 1394,793 → 1142,008 sn. Bağlama ve simge araçları 114,908 → 27,583 sn. Denetim ve aynı süreçte yapılan diğer işler 844,887 → 621,566 sn. QEMU 3738,881 → 3632,962 sn. Ayrıntılar [önce](codex114_dokum.tsv) ve [sonra](codex114_sonra.tsv).
- En pahalı soğuk kapıda 75 kullanıcı programının tamamı yine derleniyor. Boru kapısının clang maliyeti 287,094 → 338,931 sn, QEMU 283,483 → 346,073 sn. ARM ağda ilk koşunun QEMU maliyeti 112,702 → 237,79 sn oldu. İkinci ARM ağ koşusu 276,64 CPU sn ölçüldü. Aynı 410 konuk çalıştı. Bu tekrarda RAMFB sıcak olduğundan soğuk karşılaştırmanın yerine koymadım.

## Korunan koşullar

- x86 UEFI, panik, ekran, AHCI, istisna, kabuk, NVMe, PS/2 ve USB zaten `test/cekirdek_onbellek.sh` kullanıyor. Süreç kapıları UEFI üzerinden bu yola giriyor. Ayrı bağlama biçimi olan ARM D52/D53 ve görev belleği denemeleri girmiyor. Görev belleğinde bozmalar farklı kaynak üretiyor. Üretim çekirdekleri ve sabote edilmiş imajlar arasında ikili taşınmıyor.
- D52/D53 aynı kapıda sıralı. KEMGU, modül çözümleme ve süzme her seferinde çalışır. Sadece clang nesnesi paylaşılır. Kaynak, çözülen modüller, hedef, tahliye, derleyici ve clang dosyaları, süzgeç, IR baytları ve clang seçenekleri anahtardadır. Nesne kopyalanmadan önce özeti doğrulanır. objcopy özel kopyayı değiştirir. Harici assembler girdisi varsa veya önbellek kapalıysa paylaşım yapılmaz. Depo kapı sonunda silinir.
- Başlangıç nesnelerinin dış ve zayıf simgeleri, asm hedefleri, QMP sayaçları ve LLVM'nin üretebildiği bellek işlevleri korunur. Ölü kod temizliği tutulan simgeler sabitlenene kadar yinelenir. `no-builtin-calloc` özniteliği eklenir. Yalnız seçili küçük ARM konukları ve görev belleği bu yolu kullanır.
- UEFI için yalnız derleme yapan önbellek deneyi -O0 kullanır. Önbellek anahtarı düzeyi içerir. Kesme, kilit, süre ve üretim kapıları -O2 kalır. D53'teki kullanıcı programının boyut sınırı için -Oz korunur. x86 kilidinde son çekirdeği bekleyen BSP artık HLT kullanır. Bilet sahibi ve başlangıç bariyeri değişmedi. 4 ve 8 milyon artış, 4000003 ve 8000003 son bilet değerleri aynı.
- Sıcak ELF yolunda her dosyanın başlık ve segmentleri ayrı denetlenir. llvm-nm iki toplu geçişte çözümsüz ve yasak simgeleri tarar. Her dosya listede bulunmalıdır. Windows'ta tekli yol korunur. Linux wait4 ölçerinin normal tarife bağımlılığı yoktur.
- Dosyalar ve Belgeler tek PS/2 açılışında koşar. Her masaüstünün kapanışı seri çıkış koduyla doğrulanır. Konuk başlangıcı ve S5 kapanışı bu çift için artık birer kez yapılır. Eski ikinci KABUK_HAZIR ve imaj hazırlama kaydı bu nedenle tekrarlanmaz. Yanlış çalışma dizini, /ram kalıntısı veya kayıp süreç çerçevesi ikinci uygulama öncesi kapıyı düşürür. Boru betiğinin kalıcılık için yeniden açılışı, farklı matris aygıtları ve 400 MCS turu korundu.

## Yinelenen denetim

`tests/qemu/surec_kahin.py:383–390` içindeki `diskleri_koru`, 413. satırda boot bağlamının dışındadır. Konuk kapandıktan sonra finally kolunda NVMe/SATA ve ESP özetlerini denetler. Aynı girdiler başarılı çıkışta 510–511. satırlarda tekrar okunur. Örneğin `calistir_bm_x86_surec` ve `calistir_bm_x86_ekran_fare_bolum_ps2` bu yolu kullanır. Hata halinde çalışan ilk karşılaştırma ayrıca gereklidir. İki denetimi de korudum. Karar Claude'a ait.

## 41–100 ve disk kullanımı

[Ek ölçüm](codex114_ek_sonra.tsv) 60 hedefi içeriyor. Yeni toplu ELF yoluna veya küçük çekirdek yoluna giren 14 ek hedef için [taban](codex114_ek_taban.tsv) da ölçüldü. Ayrıca 93. sıradaki ortak ARM önkoşulu tabloda. 14 hedefin CPU toplamı 876,594 → 592,335 sn (%32,43 düşüş). Diğer ek kapılara önce değeri uydurulmadı. 47 ve 64 için ilk tarif eski çağrı döngüsüyle sonradan tekrar oynatıldı. Isınmış tekli ELF ve toplu ELF yolu karşılaştırıldı. Her iki kapıda da dörder QEMU, AP tarafında 2/4/8 CPU ve dört CPU'lu kabuk aynı kaldı.

Başarılı ARM ağ koşumundan sonra `build/arm_ag` 129 MiB yerine 4 KiB. Çalışma dizini başarısız olursa tanı dosyaları kalır. Bir sonraki kapıya eski geçici derleme taşınmaz.

Eşdeğer yazım ve anotasyon sırasıyla 3712 ve 2498 kez clang çalıştırdı. İki kapı da 606 kaynak kullandı. 3142 ve 1928 varyantta hata yok. 16 küçük bağlantının CPU maliyeti varsayılan 2,042 ve 2,446 sn, integrated-cc1 2,471 sn, tek iş parçacıklı lld 2,724 sn, ikisi birlikte 2,620 sn. Bu seçenekler uygulanmadı.

### Açık doğrulamalar

- 74. kapının iki işlevsel koşusu geçti. Açılış medyanları ilkinde 655,8 / 567,6 ms, ikincisinde 464,5 / 392,6 ms (konak / konuk). İkisinde de çekişme=4 nedeniyle kâhin OLCULEMEDI dedi. 650 ms sınırı hakkında karar yok.
- **C114-001** — 86. kapı `calistir_altin_sonuc` kırmızı. `bcad1bfd` tabanında da aynı olan `test/altin/sonuc.tsv` satır 3290, `test/ornekler/kem_os_x86_kabuk.kem` için ee2eeed8 sürümünün 2a5647cd331b4308… özetini bekliyor. Güncel özet 3a18bfde1199e0af… ve sonuç yine ret 1. Yazmadan yenileme 3330 satırda yalnız bu özeti farklı buldu. Kapsam dışı altın tablo korunuyor. Entegrasyon sırasında bu tek satırın yenilenmesi gerekiyor.
- Windows makinesi kullanılmadı. Windows tekli ELF yolunu koruyor. Ölçüm aracı isteğe bağlı ve Linux'a özel. Yeni derleyici kusuru gözlenmedi.
