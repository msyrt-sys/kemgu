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
