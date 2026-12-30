# Dalga 203 ilerleme

Yerel dal `codex/dalga203`, görev commit'i `57b20decd` (ebeveyn `882bc6ba1`). Saatler TSİ.
Paralel koşum ekine göre tam, geniş ve dayanıklılık takımları çalıştırılmadı.

1. 02.34 – 02.37. ARM64 RX/RT, BSP yönlendirmesi, geri okuma ve geri dönüş.
   QMP ile KVM GICv3 ve TCG GICv2/v3 INTID 33. Tabanın 200 kapısı her iki mimaride yeşil.
   Tabanın `smp105.py:50` ve `ag105.py:81` denetimleri kırmızı.
2. 02.34 – 02.37. `calistir_arm_kesme111` erken girdi, 1 ve 4 vCPU, ham kip, 143,
   dolu halka ve 20.000 bayt geçti. `make -j1 test_secili TABAN=57b20decd`
   blok, boşta uyku ve seri sınamalarından sonra yine `smp105.py:50` satırında durdu.
3. 02.35 – 02.39. PC, TCG, 1 vCPU, USB klavye. 100 tıkta 100 seri okumasından
   101 tıkta 0'a. xHCI iki kez de sıfır. QMP vektör 78 artışı ve USB tuşları geçti.
   İkinci seçili koşum (hazır ARM imajı) yine tabandaki smp105 satırında durdu.
4. 02.40 – 02.43. Tek aday, FD vekili, uç başına bekleme ve PID. İki defa
   11 tur, ilkinde PID 50,85 → 61,94 ns. İkinci seride kısa PID yolu
   52,72 → 48,09 ns. Boru 2.151,5 ns, UDP 892 ns. ARM açılış kapısı geçti.
5. 02.43. Boşta KVM tek çekirdekte 100 tık, 100 WFI dönüşü. PL011 200 → 0.
   32 komutun tamamı yankılandı. Taban ve yeni PC ile ayrı aygıt izleri de geçti.
6. Ölçümde tek yönlü TCG bellek kancası ilk başta tabanı da sıfır gösterdi.
   İki yönü kaydedip yazmaları eleyince boruda 192 ve çiftte 128 okuma tekrar
   görüldü. Yeni imajda 12 pencere sıfır, pencere dışı okuma pozitif.
7. 02.44 – 02.46. Hazır ARM ve PC çekirdekleriyle `calistir_kesme203`
   22,7 sn. TCG GICv2 ve GICv3, 8 × 64 boru, kesmesiz DTB, EOI,
   indis, uyandırma ve yoklama bozmalarının dördü yakalandı. Üçüncü
   ve dördüncü seçili koşum yine tabandaki 105 denetiminde durdu.

## Ek doğrulama

Görev metninde ayrıca numaralanmış ek havuz yok. Kapsam içindeki
gecikme ölçümü, tekrarlar ve taban karşılaştırmalarıyla devam edildi.

* 02.45 – 02.49. `calistir_cekirdek200` ARM ve PC, `calistir_ag199`
  ve önkoşulu `calistir_ag196`, `calistir_hizos186`, `calistir_onbellek197`,
  `calistir_arm_http111` ve `calistir_arm_kesme111` geçti. `calistir_kem_os_arm`
  son imajı derledi ve doğruladı. Sonraki hazır imaj aynı SHA-256'da.
* `calistir_arm_smp105` ve `calistir_ag105` kırmızı. QMP taban ve
  son imajda 48 adımıyla 0, 88 ile 8 FD gösterdi. Ağ denetiminde
  7 ve 10 kapanan TCP kaydında FD sıfır ve kapanış süresi dolu.
  İlk hata sırasıyla 50 ve 81. satır. İki test de değiştirilmedi.
* `calistir_kem_os_arm_ag` ağ, kabuk ve masaüstünden sonra
  `dalga56_arm.py:41` konak ELF denetiminde kaldı. Taban kaynakları
  doğrulanarak aynı girdi nesnesiyle yeniden derlendi. Üretilen ELF
  bayt bayt aynı. LLVM aracının sonu 0x54117058, denetim IR aracının
  0x54114000 sınırını kullanıyor. Bu sınamayı onarmak kapsam dışı.
* 02.49 – 02.51. `pay.py` yedi turda yoklama sayısı ve süresi sıfır.
  `gecikme.py` 11 çiftte dört Ctrl+C ortancası da kısaldı.
  `kiyas.py --tur 21` boru 2.156,50 ns, UDP 893 ns. Linux oranları
  0,488 ve 0,388. Bileşik çizimde +2,50 ns. Ayrıntılar bulgular belgesinde.
* `calistir_chatgpt_kopru` dil kartı ve 323 test, `calistir_bm_x86_apic`
  10 açılış geçti. `calistir_kapi_kapsam`, `calistir_tarif_tasinabilir`,
  `calistir_kapi178`, `calistir_belge154`, `calistir_belge_baglari` geçti.
  Belge envanteri eklenince `calistir_kapi_kayit` da geçti.
* Ön denetimde `calistir_altin_cikti` tabanda bulunan 13 yeni korpus
  dosyasının 26 eksik AST ve token kaydını bildirdi. Mevcut çıktılarda
  sapma bildirmedi. Korpus ve derleyici kaynaklarına dokunulmadı.

## Kapanış

* 02.54. Beşinci `make -j1 D84_ARM_HAZIR=1 test_secili TABAN=57b20decd`
  ilk dört koşum gibi `smp105.py:50` satırında kaldı.
  `calistir_bm_x86_uefi_pc` USB ve AHCI için beşer açılışta geçti.
  Kök `calistir_arm_smp_surec` TCG GICv2/v3 ve KVM GICv3 geçti.
  Son `calistir_kesme203` ARM ve PC birlikte 23,817 sn.
* `tools/altin/cikti.py --yenile` 26 yeni kayıt ekledi.
  `tools/sabotaj/denetle.py --yaz` ve `make -j1 uretilenler_yenile`
  envanteri ve yüzey haritasını yeniledi. Tabanın diğer dalgalardan
  kalmış eksik kayıtları da bu araçların çıktısına dahil.
* `calistir_altin_cikti` 4.571 satır sıfır fark. `calistir_sabotaj158`
  899 kayıt, 174 çözülemeyen aday, sıfır hata. `calistir_kapi_kayit`,
  `calistir_kapi178`, `calistir_kapi_kapsam`, `calistir_kapi_butcesi`,
  `calistir_uretilenler` (65 dosya), `calistir_belge_baglari`,
  `calistir_belge154`, `calistir_tarif_tasinabilir` ve `lint` geçti.
  Koşucunun 58 birim testinde shellcheck bulunmadığından bir atlama var.
* Altın tablo eklendikten sonra altıncı seçili koşum
  `calistir_altin_sonuc` ön denetiminde iki eksik korpus örneği buldu.
  `tools/altin/sonuc.py --isci 2 --yenile` önizlemesinde yalnız
  `cg_dongu_baslik` ve `cg_vek194_temel` için üçer yeni satır çıktı.
  İki program da beklenen 42 ile döndü. Eski satırlarda değişiklik yok.
* 02.56 – 02.58. Sonuç aracı `--yenile --onay` ile yalnız önizlemedeki
  altı satırı ekledi. Yedinci seçili koşumda 4.057 sonuç satırı,
  5 üyelik/kaynak ve 7 sonuç bozması geçti. Bu koşumda x86 QEMU
  çağrıları yerel kilitle sıraya alındı.
* Ek olarak kök `calistir_arm_smp_paralel` TCG ve KVM'de 1, 2, 4, 8
  vCPU ve aynı süreç sayılarının bütün bileşimlerinde 2.063.689 asal
  sonucunu doğruladı. Koşucu konak yükü 0,96 olduğu için hızlanmayı
  ölçüm dışı saydı.
* 02.59. Son seçili koşum altın kapılardan ve ARM sınamalarından
  sonra tekrar `smp105.py:50` satırında kaldı. Kayıt, üretilenler,
  belge bağlantıları ve lint tekrar geçti. Tabanla fark 28 izinli
  dosya. `git diff --check 57b20decd` temiz. Üretilen dört dosya
  kapanışta tek ayrı commit'e ayrıldı. Birleştirme, push ve PR yok.
