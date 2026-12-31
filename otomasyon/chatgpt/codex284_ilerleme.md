# Dalga 284 · İlerleme

31 Aralık 2026, İstanbul. Dal `codex/dalga284`. Taban `h0/k121` (f577e24ab),
görev 61f992328. Yerel çalışma, tek QEMU, tek vCPU, seri make.
Son paralel koşum eki geçerli. Her adımda ilgili kapılar kullanıldı.
Seçiciye çalışma yetkisi verilmedi. İlk iki dosyada
`python3 -B tools/kapi/kapi_secici.py --taban 61f992328` sonucu
`test_tumu` idi. Tam, geniş ve dayanıklılık takımları çalıştırılmadı.

- 03.43–03.45 · Taban kapıları calistir_kem_os_arm, calistir_masa248
  (7 ölçüm, 1.000 aç-kapa, 27 bozma) ve calistir_masa254 (42/42 ve FAT)
  geçti. Hedefler için `make -j1 -f Makefile -f tests/drivers/Makefile.drivers`
  kullanıldı.
- 03.45–03.48 · 1. bölüm. Tek ARM64 oturumunda 100 dilim ve iki
  ısınma turu. İlk FAT okumasında büyük harf varsayımı yanlıştı. Gerçek
  dizin adları ile 102 belge, 51 indirme, 153 istek doğrulandı.
  İlk aracın sürekli dizgi üretmesi 459.040 baytlık büyüme gösterdi.
  Bu sonuç ürün ölçümü olarak kullanılmadı.
- 03.48–03.52 · 2. bölüm. Girdileri ilk örnekten önce hazırladım.
  Komut karşılaştırması gerçek Enter yolunda, numaralar tek tamponda.
  Başlangıçta bir açık dosya ve bir UDP soketi sayaçları sınar.
  PC testinde indir.elf veri bölümünden bulunamadı. UEFI hazırlayıcısının
  indirme istemcisini ESP'ye koyan seçeneğiyle istekler geçti.
  QMP hem serbest listeyi hem genel bölgenin kullanılan kısmını ölçüyor.
- 03.52–03.57 · 3. bölüm. C284-001 için istek, geçmiş ve kapatma
  ayrıldı. Taban ARM64 ve x86_64 koşularında genel bölge 68.648 ve
  71.848 bayt arttı. Düzeltme sonrasında iki tam iş gününde artış sıfır,
  her birinde 153 HTTP isteği ve FAT içeriği doğru.
- 03.57–03.59 · 4. ve 5. bölümler. ARM64 ve x86_64 ölçümünde
  8.160 saat işareti, iki tuş ve her tuşta ilk ve son 62 olay.
  Aynı tuşta ortanca komut değişmedi. Süreler ayrı raporlandı.
- 03.59–04.00 · 6. bölüm. Eski masaüstü aynı kısa koşuda
  418.936 → 419.208 ile ilk ölçülen dilimde kırmızı (rc=1).
  Düzeltme ile 4 dilim, 9 istek, çıkışta 3.584 çerçeve ve
  0 soket, 12 yapay bozma, rc=0.
- 03.57–04.02 · Ek havuz. İkinci turda komut, tarayıcı açılışı ve
  belge açılışı ele alındı. Belge için yeniden boyutlama denemesi elendi.
  Üçüncü turda aynı üç işlemin çizdiği karelerde toplu karşılaştırma
  denendi ve elendi. Kalan iki iyileştirmeyle her iki mimaride 100/100,
  153 istek ve FAT geçti. ARM64 tam çizim karşısında 12/12 RGB eşit.
- 04.02–04.04 · İlk kısa kapı QEMU içinde 6,711 sn. Masa248 geçti.
  Sabotaj158 ön denetimi, tus141 satır ekleme noktasının artık tekil
  eşleşmediğini bildirdi. Düz yazı dalını yeniden ilk sıraya aldım.
  İkinci denetimde tek bekleyen fark türetilmiş envanter. Masa254 geçti.
- 04.04–04.08 · calistir_hiz176, calistir_x86_masa100 ve
  calistir_chatgpt_kopru (kart + 323 test) geçti. 04.02'de başlayan
  yedi hedeflik seri çağrı rc=0 ile bitti. Son ARM ölçümüne
  iki uçta TCP kapanışını bekleme eklendi. İlk ve son çekirdek
  ölçümünde aynı 3.803.856 bayt bulundu. Eski uygulama aynı
  denetimde yine 272 baytlık genel bölge artışından kaldı.
- 04.07–04.09 · Yeniden derlenen sürümde ARM64 ve x86_64 iş günleri
  ile ayrı piksel koşusu geçti. Her iş gününde 8.160 işaret,
  100 dilim, 14 kaynak ve 3 saat bozması. RGB 12/12, tek piksel
  bozması yakalandı. 04.09'da son kısa kapı ve 248, 254, tus141
  yeniden başlatıldı.
- 04.09–04.11 · Son seri sınama rc=0. calistir_uzun284 geçti
  (11,388 sn QEMU, 14 bozma, 9 istek). calistir_masa248 ve
  calistir_masa254 yeniden geçti. masa141_tus_arm gerçek aygıt
  yolunda 20, 200 ve 2.000 basma, bırakma ve yazma, sıfır hata.
- 04.11 · Harita ve işaret ettiği dosyalar commit edildikten sonra
  seçicinin önizlemesinde 13 hedef vardı. İki mimarinin şemsiye
  hedefleri de seçildi. Son paralel koşum ekine göre test_secili
  üzerinden bu gruplar çalıştırılmadı. Dalga kapıları ve köprü
  doğrudan koşuldu.
- 04.11 · En sonda bir kez `python3 -B tools/sabotaj/denetle.py --yaz`
  ve `make -j1 uretilenler_yenile` geçti. İki çıktı ayrı son
  commit'te. calistir_sabotaj158, calistir_kapi_kayit, calistir_kapi178,
  calistir_kapi_kapsam, calistir_uretilenler, calistir_belge_baglari,
  calistir_tarif_tasinabilir ve lint aynı seri çağrıda rc=0.
  65 türev güncel, 1.448 canlı harita satırı. Sabotaj158'de
  1.254 kayıt, 0 hata. Statik araç 525 kaydı çözemedi. Bunların
  sekizi yeni dinamik kaynak eklemeleri. QEMU sırasında her ekleme
  tekil eşleşmeyle sınandı. Geniş koşum kaydı bulunmadığı için
  yerleşim ve yaş doğrulanamadı uyarısı var.
- Yaklaşık 29 dakika. Altı bölüm, ek iki tur ve bir uygulama bulgusu.
  Tuş başına kullanıcı komutu sabit. ARM64 süre artışının kaynağı
  kesinleşmedi. Derleyici kusuru görülmedi. Dalın başlangıç commit'i
  61f992328 esas alındı. Yerel h0/k121 referansı çalışma sırasında
  ilerlediğinden doğrudan o adla fark almak başka işleri de gösteriyor.
  Kapsam denetimi ve `git diff --check 61f992328` temiz.
  Birleştirme, push ve PR yapılmadı.
