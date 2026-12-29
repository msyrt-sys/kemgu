# Dalga 197 ilerleme notu

Başlangıç 30 Aralık 2026 00.45 TRT. Taban ecf9e3cc4, bir önceki
f7aafd57a. Paylaşımlı koşumda tam, geniş ve dayanıklılık takımı yok.

1. 00.45–00.53. 52d851d77 ve ecf9e3cc4 kaynaklarıyla tekrar ölçüldü.
   9 çiftte 804748 → 738882 ns. Önceki %17 fark yinelenmedi. İlk
   aşama deneyinde LLVM yalnız QMP'nin okuduğu sayaçları sildi, geçici
   IR'de dış görünürlükle tekrarlandı. 16 sıcak açılışta 960496 →
   857264 → 80368 ns. Küçük ELF artık ortak havuzda. Eski imaj
   ikinci açılışta 9728 baytla kırmızı, yeni imajda 0 istek ve 545113
   TCG komutu. 193 kapısı önce ELF sayfalarını veri isabetine kattı.
   Pencereler eşitlenince ikinci büyük dosyada üç gerçek okuma kaldı.
   320 yuvanın son 16'sı küçük ELF'ye ayrılınca ONBELLEK193 OK 9,62 sn
   (11 bozma, 1 ve 2 vCPU, hata enjeksiyonu ve kapalı kip).

   test_secili TABAN=ecf9e3cc4 (17 hedef) ARM SMP'den sonra omur140
   sunucu etkin 248 → 264 → 248 örneğinde durdu. Aynı çekirdekte
   calistir_omur140 tekrarı tüm sütunlarda sıfır sapma. Paralel hız
   OLCULEMEDI CPU=0,97. Kaynak ve kabul eşiği değiştirilmedi.

2. 00.53–00.57. Mevcut x86 vekil ve kabuk kaynakları kapsam dışında.
   UEFI_KAYNAK ile ayrı onbellek197_pc imajı kuruldu. Varsayılan
   derleme tarifleri korunuyor. İlk öbek alt sınaması geçerli alanı
   reddetti (tekrarda SATA 4096 bayt). UEFI haritasından ayrılmış
   0x13c000 başlangıcı, 0x239a000–0x3f9a000 öbeğinin altında.
   Üç diskte 1 MiB ilk 79, tekrar 64 → 0 istek. 4 KiB tekrar 1 → 0.
   Dizinde 3 → 0 ve ikinci ELF açılışında 0 zaten tabanda da geçerli.

   calistir_bm_x86_kabuk 15 açılış geçti. İlk seçici denetimi x86
   dosyasını tanımayıp tam takım seçti, çalıştırılmadı. Harita eklendi,
   boş belge envanteri izlemeye alınınca calistir_kapi_kayit geçti.

3. 00.57–01.04. Aynı bağda tek başarılı değiştirme için yazım sayacı
   ve sürüm önkoşullu. Başarısız plan da havuzu boşaltıyor. Üç ayrı
   süreçte iki yazım biçimi ve dizin kimliği düştü, k kimliği korundu.
   ARM 2 vCPU 12 yazım / 6 flush, SATA ve USB 20/9, NVMe 20/0.
   İlk NVMe deneyinde tüm aygıtlara aynı flush koşulu yanlış çıktı.
   USB oluştur, yaz, kes, taşı ve sil de geçti. Seçici 23 hedefe
   genişledi. Paylaşımlı koşum eki uyarınca bundan sonra kendi kapıları
   ve tek tek kapanış hedefleriyle ilerliyorum.

4. 01.04–01.08. FAT zinciri ile 3 dizin sektörünü tek istekte al.
   ARM 1 MiB ilk 88 → 65, SATA/NVMe/USB 79 → 65. 64 veri isteği
   ve 32 sektörlük bir FAT penceresi. İlk x86 dizin denemesinde fazladan
   16 KiB alındı, önden FAT okumayı büyük dosyaya sınırlayınca 1536
   bayt / 1 istek. ARM 193 ilk bozma araması yeni işlevdeki aynı
   koşulu da saydı. Eski işlevlerin sınırına çekildi, 11 bozma ile
   ONBELLEK193 OK 9,62 sn. Taban PC yazım ve flush farkları üç
   aygıtta da aynı. calistir_chatgpt_kopru, hiz176, onarim181 geçti.

5. 01.08–01.18. Sağlam BIOS/virt ve 16 tekil bozmada iki hedefin
   çıkış kodları tam eşleşti. İlk deneyde iptal bozması sonraki
   önkoşulda görüldü, ayrı denetim öne alındı. Dalga 193'ün eski
   bozuk imajı ikinci iptal yolunda toparlanıyordu. Tekil ve toplu
   iptallerdeki kimlik silmeyi birlikte bozunca 14/15/17/20/21/34/32
   kodları alındı. Öğeyi yalnız ilk kurulumda sıfırlama deneyi geçici.

   onbellek197_kenar 20 sn. Dolu FAT iki kopyada doğrulandı. Açık
   tanıtıcıyı tutan ebeveyn çocuk yazarken bekledi, B'yi okudu. QMP
   quit sonrası aynı imajda B. İlk UEFI hub denemesi kabuğa düştü.
   NVMe'den açarak USB'yi aynı porta yeniden taktım, yeni ortamda C.
   ARM ayırma/nesil 193, 50 kesinti Dalga 49, x86 NBD 20 kesinti ve
   11 flush grubu, v1-kesinti 10 tur, SMP dosyalar ve UEFI kabuk yeşil.
   197 ilk çağrıda Python imaj adı çakıştı, imaj197 adıyla 44 sn geçti.
   Ek sayaç tekrarında kabuk14 kendi içinde iki konuk başlatınca
   kısa süre 3 QEMU görüldü. Ek konuk durduruldu, kalanlar sıralandı.
   Seçici FAT değişikliğiyle 216 hedef seçti. Tam takım koşulmadı.

6. 01.12–01.22. olc197.py ile ARM64 KVM ve Linux 9, x86_64 TCG
   3 çift. PC PIT frekansı QMP ile okundu. Ayrı 9 çift 193 öncesine
   göre süreç başına 480028 → 132874 ns, %72,3 azalma. 193 tabanına
   göre ARM 348682 → 142104 ns. Yazma sonrası 4 KiB okuma ARM
   229736 → 2124, x86 1867849 → 33150 ns. İlk küçük okuma iki
   mimaride uzadı. 17 satırın bütün sayısal hücreleri ölçüm çıktıları
   ile karşılaştırıldı. Dosya ve saat ayrıntıları bulgular belgesinde.
   Kök veya belgeler altında yeni okur belgesi yok, belge envanteri
   193 gibi yalnız başlık içeriyor. Görev metninde ek havuz listesi yok.

   01.18 tarif, kapsam, bütçe (58 sınama, 1 atlama), kayıt ve 178
   geçti. İlk lint beklenen yüzey haritası farkında durdu. Envanter
   ön denetimi de yalnız tablo farkı bildirdi. kabuk14 10 tur geçti.

Ek sınamalar. 01.22 belge bağlantıları, belge154 ve x86 dosyalar
(10 gezgin, 10 salt okunur) geçti. 01.23 dolu diskte tam -28 ve
başarısız yazımdan sonra ilgisiz kaydın da düşmesi iki mimaride
QMP ile doğrulandı. USB çıkarma ve takma sonrası hem kullanıcı
çağrısı hem kabuk denetlendi. onbellek197_kenar 26 sn.

01.23–01.26. x86 sayımına tam modül isimleri eklendiğinde 1 MiB
67 469 988 komutla 15 milyon tavanını aştı. FAT sektörleri bellekte
olsa da her çağrı aynı zinciri baştan yürüyordu. Tek doğrulanmış
imleçle SATA 3 608 142 komut. Sınır değişmedi. Son PC imajı f901debc87f8.
Yeni 3 çift önceki PC sürelerini güncelledi. 1 MiB ilk 580303533 →
191770586, tekrar 585399560 → 2602706, yazma altında 1872330 →
31420 ns. ARM güncel aşama deneyinde bilgi 6896, okuma 21720 ve
toplam 79736 ns. Son calistir_onbellek197 hazır çekirdeklerle 44 sn,
onbellek197_kenar 24 sn. Üretim derlemesi ve 2 mimarinin 16'şar
tekil bozması geçti. Derleyici kusuru saptanmadı.

## Kapanış

01.26–01.28. tools/sabotaj/denetle.py --yaz ve uretilenler_yenile
birer kez çalıştı. Yalnız codex158_envanter.tsv ve KAPI_YUZEY_HARITASI.md
değişti. Son denetimde 65 türev güncel. Sabotaj158 856 kayıt, 131
çözülemeyen kalıp, 0 hata. Geniş koşum kaydı olmadığından yerleşim
doğrulanmadı uyarısı var. Bütçedeki 58 koşucu sınamasının biri
shellcheck kurulu olmadığı için atlandı. Ağdan indirme yapılmadı.

- Geçti — calistir_kem_os_arm, calistir_onbellek193,
  calistir_onbellek197, onbellek197_kenar, calistir_hizos186,
  calistir_hiz176, calistir_onarim181, _dalga49-arm-fs.
- Geçti — calistir_bm_x86_kabuk (son tekrar 15 açılış),
  calistir_bm_x86_uefi_kabuk, calistir_bm_x86_kabuk14,
  calistir_bm_x86_dosyalar, calistir_bm_x86_smp_surec_dosyalar,
  calistir_bm_x86_v1_kesinti, calistir_x86_bolum_kesinti.
- Geçti — calistir_sabotaj158, calistir_kapi_kayit, calistir_kapi178,
  calistir_kapi_kapsam, calistir_kapi_butcesi, calistir_uretilenler,
  calistir_belge_baglari, calistir_belge154, calistir_tarif_tasinabilir,
  lint ve calistir_chatgpt_kopru (kart ve 322 sınama).
- ecf9e3cc4 tabanına göre 26 izinli dosya. git diff --check temiz.
  Teslim takımı ve birleştirme entegrasyona bırakıldı.
