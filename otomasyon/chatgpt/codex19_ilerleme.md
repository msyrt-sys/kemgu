# Dalga 19 ilerleme kaydı

Başlangıç 2026-11-28T23:11:21+03:00.

## Bölüm 1 — ARM tabanı ve KVM

76 gerçek ARM çağrısı, 74 araç kontrolü ve Python ağ koşumu ayrıldı. Duman çekirdeği iki hızlandırıcıda geçti. TCG/GICv2 aynı OS imajının son satırına ulaştı. TCG/GICv3 sekiz, KVM/GICv3 34 OK satırından sonra son başarı satırına ulaşamadı. Sanal sayacın frekansı TCG’de 62,5 MHz, KVM’de 1 GHz. İş kuyruğunda 20’şer denemenin TCG’de 1, KVM’de 3 tanesi KISMI oldu. DTB ve tek çekirdek heap tabanı bağımsız okundu. Taban tam takım rc=2, eski ARM kapılarının koşumu rc=0. Bölüm süresi 36 dk 4 sn. Ölçüm bölümünde sabotaj istenmedi.

```text
=== ZAMAN RAPORU: duvar saati 30 dk 35 sn · 193 kapı · kapı toplamı 4 sa 47 dk 30 sn · derleme/diğer 02 dk 21 sn ===
       08 dk 54 sn  %29.1  calistir_bm_x86_ekran_fare
       08 dk 54 sn  %29.1  calistir_bm_x86_ag_saglamlik_self_aktarim
       08 dk 31 sn  %27.9  calistir_bm_x86_ps2_irq_self
       08 dk 27 sn  %27.6  calistir_bm_x86_dosyalar  🔴
       06 dk 58 sn  %22.8  calistir_bm_x86_tftp_teshis
       06 dk 49 sn  %22.3  calistir_bm_x86_ps2_irq_c
       06 dk 34 sn  %21.5  calistir_bm_x86_v1_tam
       06 dk 33 sn  %21.4  calistir_bm_x86_kaynak_editor
       06 dk 21 sn  %20.8  calistir_bm_x86_cok_surec_cocuk
       06 dk 12 sn  %20.3  calistir_bm_x86_kaynak_cocuk
       06 dk 04 sn  %19.8  calistir_bm_x86_apic
       06 dk 02 sn  %19.7  calistir_kem_os_pc_matris_gpt
       06 dk 00 sn  %19.6  calistir_kem_os_pc_matris_mbr
       05 dk 57 sn  %19.4  calistir_bm_x86_surec
       05 dk 51 sn  %19.2  calistir_bm_x86_duzenle
       04 dk 06 sn  %13.4  calistir_cekirdek_onbellek  ⚠ BÜTÇE (246.393 sn > 138 sn)
       02 dk 42 sn  % 8.8  calistir_bm_x86_disk  ⚠ BÜTÇE (161.738 sn > 158 sn)
       02 dk 04 sn  % 6.8  calistir_asan_denetim  ⚠ BÜTÇE (124.325 sn > 83 sn)
       01 dk 46 sn  % 5.8  calistir_bm_x86_saglamlik  ⚠ BÜTÇE (105.832 sn > 104 sn)
       01 dk 36 sn  % 5.2  calistir_codegen_diff  ⚠ BÜTÇE (95.991 sn > 60 sn)
       01 dk 28 sn  % 4.8  calistir_bm_x86_pci16  ⚠ BÜTÇE (88.115 sn > 84 sn)
       01 dk 24 sn  % 4.6  calistir_bm_x86_acilis_suresi  ⚠ BÜTÇE (84.175 sn > 77 sn)
       00 dk 21 sn  % 1.2  calistir_gorev_rho  bütçe yok
  başarısız: calistir_bm_x86_dosyalar
  disk: build 928M · boş 225 GiB
Disk build: önce 6717440 B, sonra 972808192 B, büyüme +966090752 B
Geçici dizin: önce 0, sonra 2, yeni 2
  yeni: build/surec.WgZQK1
  yeni: build/surec_gunluk.wjDPYD
```

İlk tam takımda C turundaki x86 gezgin açılışı konukta `HATA bulunamadi` verdi. Self-host turu geçti. İki tanı dizini korundu. Aynı kaynakla ikinci tam ölçüm ayrıca başlatıldı.

## Bölüm 2 — GICv2 ve GICv3

DTB seçimi, GICR eşleme ve uyandırma, PPI, grup 1 CPU arayüzü, IAR/EOI ve SGI gönderimi eklendi. TCG’de aynı OS imajı iki GIC ile bütün fazları geçti. QMP 79 ve 73 tık ölçtü. WAKER, sürüm seçimi ve EOI sabotajlarının üçü de ayrı koşumda rc=1 verdi. EOI’siz çekirdek tek tıkta kaldı. Çekirdek, ağ, seçici, bütçe, bare-metal paritesi, tip kontrolü ve köprü kapıları birlikte rc=0 verdi. KVM ön denemesinde kalan üç faz bulgulara yazıldı. Uygulama ve bölüm kapıları 23:47–00:04, yaklaşık 17 dakika.

## Bölüm 3 — ARM QEMU yürütücüsü (kısmi)

TCG/KVM seçimi, satırla çıkış, gerçek dönüş kodu ve seri dosyası merkezi yürütücüde. 69 sabit bekleme taşındı. OS kapısı ayrıca iki TCG sürümünü ve uygun makinede KVM'yi QMP ile denetliyor. Ağ ve özel DTB kapıları aynı seçimi kullanıyor. Duman tarifi 8,042 saniyeden TCG'de 0,339, KVM'de 0,298 saniyeye indi. Taşınan hedeflerin TCG ölçümü rc=0. KVM'de yalnız MCS örneği aralıklı kırmızı. Altı etkin ağ keşfi/pentest hedefi eski tariflerinde. Yanlış bitiş satırı ve /dev/kvm yokken zorunlu KVM denemelerinin ikisi de rc=1 verdi. Hedef bazında süreler, MCS konuk ölçümü ve kapsam bulgularda. Ölçüm ve uygulama 00:04–00:17 arasında tamamlandı.

## Bölüm 4 — KVM kapıları ve süre ölçümü (kısmi)

Aynı imaj GICv2/TCG, GICv3/TCG ve GICv3/KVM üzerinde geçti. QMP ve seri koşumlarının çıkış denetimi ortaklaştırıldı. KVM tam takımında 192 kapı, 28 dk 33 sn, rc=2. Tek kırmızı 20 bin satır derleme süresi (0,4012 sn > 0,39 sn), bağımsız tekrar 0,2907 sn ve rc=0. Tam takımın KVM imajında v2 seçimine zorlayan gerçek sabotaj ARM kapısını kırmızıya çevirdi. Bölüm kapıları normal kaynakla rc=0. ARM bütçeleri ölçümlerle güncellendi. Standart MCS testindeki KVM hatası ve altı etkin ağ keşfi/pentest hedefi açık. Bölüm süresi 33 dk 10 sn.

## Bölüm 5 — Kuyrukta iki çekirdeğin de iş alması

İki çekirdek de ilk işi aldıktan sonra serbest iş çekmeye devam ediyor. Her açılışta iki iş sayacı ve 20540 toplamı host hesabıyla denetlendi. Temiz TCG ve KVM 100’er açılışta 0 KISMI. Beklemeler çıkarılınca ilk KVM serisi 0/100 KISMI, aynı host CPU’yu paylaşan vCPU’larda 77/100 KISMI ve rc=1. Aynı yerleşimde temiz imaj 100/100 geçti. ARM görev deneyleri ve UART betiği olaya bağlandı. Bölüm kapıları rc=0. Tam takım rc=2. 25 dk 33 sn ve 192 kapı. Tek kırmızı, aynı 20 bin satırlık girdi için derleyici süre sınırıydı (takımda 0,397 sn > 0,39 sn). Bağımsız tekrarda 0,2483 sn ve rc=0. ARM çekirdek ve ağ kapıları takım içinde de geçti. Bölüm süresi 35 dakika.

## Bölüm 6 — İstisna seviyesi ve zamanlayıcı

Aynı duman imajı EL1 ve EL2 birincil girişlerinden geçti. Tam OS için desteklenen EL1 yolu ile üç GIC/hızlandırıcı hücresi yeşil. Açık EL2 ile tam OS, MMU deneyi sırasında istisnada durdu. TCG’de CNTFRQ 62,5 MHz, KVM’de 1 GHz. Seri sayaçları ve QMP’den host zamanıyla okunan kesmeler 100 Hz çevresinde. Sabit aralık sabotajı KVM’de yaklaşık 1598 Hz ve rc=1 verdi. Bölüm kapıları rc=0. Süre 5 dakika.

## Bölüm 7 — D-490 ve KVM

Temiz ve dört NOP’lu ELF ile KVM’de iki ve dört vCPU üzerinde 100’er açılış. Dört hücrenin tamamı 100/100 geçti. Konuk EL1 FWB=1 okudu. İkinci aşama önbellek nitelikleri olası açıklama, fiziksel D-490 açık. Bölüm kapıları rc=0. Süre 2 dakika.

## Bölüm 8 — İkincil ARM çekirdekleri

DTB keşfi, HVC/SMC PSCI çağrısı ve ayrı yığın/vektör/MMU/FP/TPIDR kullanan AP girişi eklendi. 1/2/4/8 vCPU, TCG v2/v3 ve KVM v3 olmak üzere 12 hücre geçti. Örtüşen yığın SP kurulmadan reddedildi; başarısız CPU_ON dönüş kodu görmezden gelindiğinde çevrimiçi kapısı kırmızı kaldı. İki sabotaj rc=1. Tek CPU heap tabanı korundu. Sıralı faz satırları aynı, tekrar sayısına bağlı ham UART farklı. Bölüm kapıları rc=0. Süre 9 dakika.

## Bölüm 9 — Her CPU’da GIC ve CNTV

V2 bankalı kayıtlar ve v3 yeniden dağıtıcıları üzerinden her CPU, kendi PPI 27 kesmesini kullandı. 12 matris hücresinde seri, QMP ve host zamanı doğrulandı. Yalnız BSP’yi uyandıran sabotaj TCG’de rc=1, KVM’de rc=0. KVM’in çekirdek içi VGIC gözlem farkı ve ölçülen tıklar bulgularda. Bölüm kapıları rc=0. Süre 5 dakika.

## Bölüm 10 — Bilet kilidi

TCG’de LDAXR/STLXR, Spark KVM’de LDADDAL. 2/4/8 CPU üzerinde her çekirdek 2048 artışı tamamladı. 8 CPU’da 16384 ayrı bilet, FIFO giriş sırası, ters sıra reddi ve IRQ geri yüklemesi doğrulandı. Olağan yükleme/yazmaya çevrilen ayrı imajda KVM’de yük deneyinin üç koşumunda sırasıyla [2, 0, 71] sayısal güncelleme kaybı ölçüldü. Bölüm kapıları rc=0; ara regresyon rc=0. Tam takım yeşil. Süre 32 dakika.

## Bölüm 11 — SGI çağrı, yanıt ve duruş

2/4/8 vCPU, TCG v2/v3 ve KVM v3 ile her kaynak/hedef çifti ve tüm çekirdeklerde duruş doğrulandı. Sekiz CPU’da imaj başına 64 çift ve 128 gidiş-dönüş. Çağrı EOI sabotajında üç arka uçta da ilk uzak yanıt alındı, ikinci çağrı gelmedi ve rc=1. Bölüm kapıları rc=0. Süre 4 dakika.

## Bölüm 12 — Heap ve çerçeve sahipliği

Kilitli heap girişleri ve 256 fiziksel çerçevelik ayırıcı eklendi. 4/8 vCPU × TCG/KVM’de 64 tur, ortak sahiplik ve sızıntı 0. AP çağrı ağında bölge tahsisi 0. Tek CPU heap ölçümü tabanla aynı. AP heap kilidi çıkarıldığında sahiplik denetimi her iki KVM kapısını kırmızıya çevirdi. Canlı heap bozulması üretilmedi. ARM ve ilgili x86 kapıları rc=0. Süre 6 dakika.

## Bölüm 13 — TLB bakımı

TCG v2/v3 ve KVM v3 altında AP önce imzayı okudu, eşleme kalkınca AP ve BSP düzey 3 çeviri hatası gördü; 256 çerçeve geri geldi. Yerel VAE1 ikilisi komut denetiminde reddedildi; KVM’de eski çeviriyi kullanma deneyi uygulanmadı. Bölüm kapıları ve düzeltilen tekil modül paritesi geçti. Süre 5 dakika.

## Bölüm 14 — EL0 süreç zamanlaması

Dört süreç dört gerçek çekirdekte, her birinin PID/TTBR0/özel sayfası ve iki BSP disk servisi doğrulandı. Üç GIC/hızlandırıcı hücresi ve self-host KVM yeşil. İş çalma konukta çıkarılınca üç hücrede de maskeler [1,1,1,1], topoloji kapısı kırmızı. Normal çok çekirdekli açılışa kimlik ve çıkış denetimi eklendi. Bölüm kapıları rc=0. Süre 7 dakika.

## Bölüm 15 — Paralel asal sayımı

TCG ve KVM’de 32 hücrenin tümü doğru. 4 süreçte KVM 1→4 vCPU 2.770×; tek çekirdeğe kilitleme sabotajı 1.018× ve rc=1. Tam -j10 regresyonu rc=0. === ZAMAN RAPORU: duvar saati 24 dk 06 sn · 200 kapı · kapı toplamı 3 sa 47 dk 37 sn · derleme/diğer 00 dk 00 sn === Süre 28 dakika.

## Bölüm 16 — Sağlamlık

On iki hücrede istisna yığınının gerçek SP değeri ve zaman aşımı sonrası tüm CPU’ların duruşu doğrulandı. SGI atlanınca diğer üç CPU tık üretmeye devam etti, 3/3 kırmızı. Tek çekirdek heap tabanı korundu. Önceki yürütücüye taşınmış 65/65 ARM OS hedefi iki hızlandırıcıda geçti. Eski altı etkin ağ tarama hedefi regresyona dahil edilmedi; aralıklı KVM MCS bulgusu açık. Süre 5 dakika.

## Bölüm 17 — FAT32 dizin önbelleği

Gerçek ayrıştırma sayıları mkdir 3→1, cp 9→3, mv 15→5. Sabit anahtar, önbelleği kapatma ve yerinde sektör değişikliği sabotajları ayrı ayrı rc=11. Host C/self, x86 dosyalar, disk/fsck, USB, kabuk ve ortak kapılar geçti. İşlemler arası önbellek eklenmedi; bağlama izni değişince QMP kuşak sayısı 0→0, ilk yazma 0→1. C19-001 kaydedildi. Süre 15 dakika.

## Bölüm 18 — Dosya tanımlayıcısı yalıtımı

x86 C/self, 4 vCPU: fd=3, üç EBADF, ayrı dosya ve çocuk çıkışından sonra doğru ebeveyn konumu. Ortak boş tablo sabotajı gerçek kâhini başlangıçta kırdı; açık A dosyası canlı paylaşılmadı. ARM’de fd tabanlı sistem çağrısı yok. İlgili x86 ve ortak kapılar geçti. Süre 14 dakika.

## Bölüm 19 — KVM, TCG ve paralel stres regresyonu

| Koşum | Kapı | Duvar süresi | rc | ARM QEMU kapılarının toplamı (sn) |
|---|---:|---:|---:|---:|
| Başlangıç TCG -j10 | 193 | 30 dk 35 sn | 2 | 53.1 |
| Son KVM -j10 | 201 | 24 dk 43 sn | 0 | 125.3 |
| Son TCG -j10 | 201 | 24 dk 34 sn | 0 | 104.1 |
| Son KVM -j20 | 201 | 19 dk 02 sn | 0 | 123.4 |

TCG koşumu CI hızlandırıcı seçimini kullandı. Üç son koşum da rc=0. ARM kapısı başına saniyeler, bütçe aşımları ve konuk başlatma sayıları bulgularda. Bu ölçüm bölümünde sabotaj tanımlanmadı. Bölüm süresi 69 dakika.

## Bölüm 20 — Belgeler ve son denetim

ARM SMP mimarisi, H14, x86 H9j/E3f, yürütücünün KVM/TCG kullanımı, sabotaj envanteri ve D-490 fiziksel notu güncellendi. Belgelerle tekrar KVM -j10 tam takım rc=0. ZAMAN RAPORU: duvar saati 24 dk 11 sn · 201 kapı · kapı toplamı 3 sa 48 dk 45 sn · derleme/diğer 00 dk 00 sn. Yeni sabotaj tanımlanmadı. Bölüm süresi 24 dakika.

[ARM SMP mimarisi](https://github.com/msyrt-sys/kemgu/blob/codex/arm-smp-dalga19/belgeler/KEMGU_OS_ARM_SMP.md) · [Kapı süreleri, gerçek sabotaj sonuçları, C19-001 ve kalanlar](https://github.com/msyrt-sys/kemgu/blob/codex/arm-smp-dalga19/otomasyon/chatgpt/codex19_bulgular.md)

## Kapsam

ARM64 virt üzerinde GICv3, KVM ve SMP, ortak FAT32 sürücüsünde işlem içi dizin önbelleği, x86 üzerinde süreç başına fd yalıtım kapısı. Fiziksel donanım ölçümü Mehmet’in iş listesinde. İşlemler arası FAT önbelleği için gerekli bağlama sürümü Bölüm 17’de ölçüldü.

## Test

Spark üzerinde ARM64 TCG/KVM ve x86_64 TCG kullanıldı. Makefile’a 10 yeni adlandırılmış ARM kapısı eklendi. FAT ve fd denetimleri mevcut kapılara bağlandı. Tam takım komutu `make -j10 --output-sync=target test_tumu_olcum`, stres komutu `make -j20 --output-sync=target test_tumu_olcum`. Hızlandırıcıya göre sonuçlar Bölüm 19’da, belge koşumu Bölüm 20’de.

## Dil özellikleri

ARM mimari birimleri mevcut çıplak çağrı düzenini ve satıriçi AArch64 komutlarını kullanır. CPU’lar arası durum ham bellekte tutulur. Yeni tekkez veya yetki türü kullanımı yoktur. IRQ girişlerinin bu çalışmadaki kanıtı konuk ölçümüdür. Gerçekzamanlı niteleyicisiyle WCET doğrulaması yapılmadı.

## Dosya değişiklikleri (whitelist kontrol)

<details>
<summary>Başlangıç commit’ine göre değişen yollar</summary>

```text
.github/workflows/ci.yml
Makefile
belgeler/ARM64_Fiziksel_Donanim_Kontrol_Listesi.md
belgeler/KEMGU_OS_ARM_SMP.md
belgeler/KEMGU_OS_Donanim_Yol_Haritasi.md
belgeler/KEMGU_OS_Sabotaj_Envanteri.md
belgeler/KEMGU_Test_Altyapisi.md
boot/start_aarch64.S
drivers/fs/fat32_imaj.kem
drivers/fs/fat32_sektor.kem
drivers/fs/fat32_sektor_yaz.kem
otomasyon/chatgpt/codex19_bulgular.md
otomasyon/chatgpt/codex19_ilerleme.md
runtime/kem_dtb.kem
runtime/kem_gorev.kem
runtime/kem_mmu.kem
runtime/mimari/arm64/kem_cerceve_hw.kem
runtime/mimari/arm64/kem_gic_eski_hw.kem
runtime/mimari/arm64/kem_gic_hw.kem
runtime/mimari/arm64/kem_ipi_hw.kem
runtime/mimari/arm64/kem_kilit_hw.kem
runtime/mimari/arm64/kem_panik_hw.kem
runtime/mimari/arm64/kem_smp_hw.kem
runtime/mimari/arm64/kem_surec_hw.kem
runtime/mimari/arm64/kem_tlb_hw.kem
runtime/mimari/arm64/kem_zaman_hw.kem
test/bare_metal/smp_queue_arm.c
test/baremetal_diff_harness.sh
test/bm_x86_surec_harness.sh
test/check_kapisi.sh
test/kapi_butce.tsv
test/kapi_haritasi.tsv
test/kullanici/surecden.kem
test/ornekler/kem_os.kem
test/ornekler/kem_os_x86_kabuk.kem
test/ornekler/kem_os_x86_vfs_ortak.kem
test/x86_heap_bagla.py
tests/drivers/fs/fat32_sektor_yaz_test.kem
tests/qemu/ag_arm_kahin.py
tests/qemu/arm_bellek_kahin.py
tests/qemu/arm_bellek_konuk.kem
tests/qemu/arm_deney_derle.py
tests/qemu/arm_dtb.py
tests/qemu/arm_dtb_ornegi.py
tests/qemu/arm_gic_kahin.py
tests/qemu/arm_ipi_kahin.py
tests/qemu/arm_ipi_konuk.kem
tests/qemu/arm_kilit_kahin.py
tests/qemu/arm_kilit_konuk.kem
tests/qemu/arm_kuyruk_kahin.py
tests/qemu/arm_paralel_kahin.py
tests/qemu/arm_paralel_konuk.kem
tests/qemu/arm_saglamlik_kahin.py
tests/qemu/arm_saglamlik_konuk.kem
tests/qemu/arm_smp_kahin.py
tests/qemu/arm_surec_kahin.py
tests/qemu/arm_surec_konuk.kem
tests/qemu/arm_tlb_kahin.py
tests/qemu/arm_tlb_konuk.kem
tests/qemu/arm_zaman_kahin.py
tests/qemu/arm_zaman_konuk.kem
tests/qemu/surec_kahin.py
tools/qemu_arm.py
```

</details>

## Sonraki adım

Fiziksel ARM kartında D-490 ölçümü ve KVM’de aralıklı sayım kaybı veren eski MCS örneğinin incelenmesi. Derleyici bulgusu C19-001 için küçük örnek bulgular kaydında.
