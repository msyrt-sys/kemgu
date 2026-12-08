# Dalga 24 ilerleme

Çalışma `codex/dalga24` dalında, `6fd7d8c3` görev commit'inin
üzerinde başladı.

## Bölüm 1 — G50

- Yük kayıtlarında eski pcap sayacı, yinelenen FIN'i ve önceki veri
  aralığının içinde başlayan yeniden iletimi kaçırdı. Yeni sayım gerçek
  QEMU kapanışı, bağlantı başına sıra alanı ve konuk sayacıyla tam
  eşitlik arıyor.
- Tam 4 MiB ısındırmalı kapı C ve self-host ile geçti. İlk FIN'in
  onaylanmadığı 64 KiB deneyinde iki derleyici de `5=5` verdi.
- FIN sayımını kaldıran değişiklik iki derleyicinin kaydını,
  yalnız başlangıç numarasını karşılaştıran değişiklik ise
  C'nin gerçek yük kaydını kırmızıya düşürdü.
- 18 CPU işçisi altında 10 taban turu tamamlandı. Eski sayaç
  20 derleyici kaydının altısında eksik saydı. Yeni sayaç aynı
  20 kaydın ve 10 bağımsız sonraki turdaki 20 kaydın tümünde eşleşti.
  Atlanan doğrulama yok.

## Bölüm 2 — Yük taraması

- Dalga 23 taramasına sekiz QEMU senaryosu eklendi. 32 kapı
  ve 99 kararın 96'sı ilk taramada geçti. Üç disk turunu
  RAM disk önkoşulunu kapsamayan dış süre sınırı durdurdu.
- Make bağımlılık ağacıyla dış süre hesabı düzeltildi. Disk
  kapısı, kesintisiz 18 CPU işçisi altında 527,60, 458,04
  ve 455,04 sn'de üç kez geçti.
- ARM'da aynı çekirdek ürünlerini kullanan üç kapı tek gruba
  alındı. ARM kabuk paritesi KVM'de iki derleyiciyle üçer kez
  geçti. DNS seçimi, disk önkoşul bütçesi ve ARM grup ayrımı
  sabotajları beklenen kırmızıyı verdi.

## Bölüm 3 — Tam takım süresi

- Taban 1164,28 / 1139,73 / 1141,78 sn. Ayrık düzen
  970,74 / 973,32 / 978,49 sn. Altı tur rc=0 ve 240
  kapıda aynı 529 tarif sonucu. Geçici dizin sıfır.
- Disk zinciri aynı Make iş sunucusunu paylaşan iki koldan
  birine alındı. Disk tarifi yaklaşık 15 dakika yerine
  100. saniyede başladı. 16 dakika medyan hedefi 13,32 sn
  farkla açık kaldı.
- 64 MiB okuma denetimi aynı baytları tam64 sözcüklerle
  karşılaştırıyor. Son bayt sabotajı iki derleyicide de
  kırmızı. Kapsam denetimi fazladan kapı sabotajını yakaladı.

## Bölüm 8 — Eşzamanlı TCP

- C ve self-host x86 QEMU'da 8 eşzamanlı akış, dokuzuncu başlatma
  sınırı ve iş toplandıktan sonra yuva kullanımı doğrulandı.
- Tek bayt sabotajı iki derlemede de kırmızı. ChatGPT köprüsü yeşil.

## Bölüm 9 — DHCP

- C ve self-host x86 QEMU'da 8 sn kira, T1 unicast yenileme, bağlantı
  kapanınca adresin bırakılması ve farklı adresle dönüş yeşil.
- T1 ACK atlama sabotajı iki derlemede de kırmızı.

## Bölüm 10 — HTTP/1.1

- Mevcut istemci ve sunucu kapısı iki derlemede yeşil.
- Yeni kapıda aynı sokette iki yanıt ve 3001 tik sonra boşta FIN görüldü.
  1000 tiklik zaman aşımı sabotajı iki derlemede de kırmızı.

## Bölüm 12 — USB depolama

- 64 MiB yazma/okuma ve SHA-256, C/self-host QEMU'da geçti. QEMU BOT
  izinde toplu komut 64 KiB. İlk olay yoklaması 125 µs aralığa inince
  iki tekrarın ikisinde de C ve self-host yazma/okuma süreleri düştü.
- USB qtest ve zaman bütçesi yeşil. Tek bayt sabotajı iki derlemede kırmızı.

## Bölüm 13 — USB seri

- `seri oku` ve `seri yaz <metin>` QEMU FTDI ile C/self-host
  çekirdeğinde çift yönlü çalıştı. USB aygıt kimliğini değiştiren
  sabotaj iki turda kırmızı.
- CDC ACM uç seçimi, Union doğrulaması ve hat ayarı iki derleyicide
  geçti. Canlı CDC ACM aygıtıyla aktarım doğrulaması açık.

## Bölüm 14 — FAT32 bütünlüğü

- `fsck` sahipsiz kümeyi, çapraz zinciri ve dosya boyu farkını
  bildiriyor. `fsck --onar` yazılabilir bağda sahipsiz kümeleri
  serbest bırakıyor ve FSInfo'yu güncelliyor.
- C/self-host QEMU, salt-okunur disk karşılaştırması ve `fsck.fat`
  doğrulaması geçti. Boy denetimi sabotajı iki turda kırmızı.

## Bölüm 15 — Disk doluluğu

- C/self-host QEMU, 12 MiB FAT32 son küme, ENOSPC ve silme sonrası
  yeniden yazma geçti. İki boş kümeli sabotaj kırmızı.
- 64 MiB küçük-yazma yolu önbellek sınırına takıldı. Kota açık.

## Bölüm 16 — Kabuk betikleri

- x86 yürütücüsü `eğer/değilse/son`, `iken/son`, `$1..$9` ve
  `$#` ile çalışıyor. İç içe çağrılar üst betiğin argümanlarını koruyor.
- C/self-host QEMU'da koşul, döngü, argüman, eksik blok ve sonsuz
  döngü kapıları geçti. Koşul sonucunu ters çeviren sabotaj iki
  derlemede rc=1 verdi.

## Bölüm 17 — Düzenleyici

- x86 ve ARM `duzenle`, satır panosunu ve sekiz belge tamponunu
  kullanıyor. Ctrl+O açar, Ctrl+T belge değiştirir, Ctrl+V yapıştırır.
  Satır kopyalama x86'da Ctrl+Insert, ARM'da Ctrl+C.
- Unicode kopyalama, boş pano, belge değiştirme, geri alma ve disk
  içeriği x86 ve ARM KVM'de C/self-host ile doğrulandı. Boş aralık
  kopyalayan sabotaj dört koşumda kırmızı.

## Bölüm 18 — Süreç ölçümü

- x86 `top`, yaklaşık 100 ms'lik örnekte süreç başına CPU payını,
  ayrılmış belleği ve durumu gösteriyor. `ps` satır biçimi korundu.
- C/self-host QMP, tek ve iki vCPU'da yürüyen ile uyuyan süreçleri,
  çerçeve hesabını ve iadesini doğruladı. Belleği bir sayfa fazla
  gösteren sabotaj iki derlemede kırmızı.

## Bölüm 19 — ARM envanteri

- Dalga 23 Bölüm 4–10, iki ARM KVM derlemesinin kapılarıyla
  karşılaştırıldı. Betik blokları ve düzenleyicinin bazı kısayolları
  Bölüm 20 için kaydedildi.

## Bölüm 20 — ARM paritesi

- ARM seri kabuğu ortak betik ayrıştırıcısını kullanıyor. Koşul,
  döngü ve argümanlar ön plan ve arka plan betiklerine bağlandı.
- ARM düzenleyici harf duyarlılığı, değiştir ve yinele kısayollarını
  kazandı. C/self-host ARM KVM kapısı ve FAT kâhini geçti. Koşul
  sonucunu ters çeviren sabotaj iki derlemeyi düşürdü.

## Bölüm 21 — Açılış süresi

- PIT'in bağımsız kanallarının ölçümleri örtüştürüldü. Eşli
  self-host medyanı konakta 609,6'dan 597,0 ms'ye, konukta
  491,7'den 467,1 ms'ye indi.
- `calistir_bm_x86_acilis_suresi` 650 ms eşiğinde geçti.
  Kalibrasyon beklemesini 60 kesmeye çıkaran sabotaj iki
  derlemede eşiği aştı.

## Bölüm 22 — Kullanıcı kılavuzu

- Betik yapıları, düzenleyici kısayolları, süreç ölçümü, USB
  seri ve FAT32 onarımı ilgili QEMU kapılarıyla eşlendi.
- `calistir_bm_x86_belge15` C/self-host ile altı program
  örneğini ve 60 komutun yardım metnini doğruladı.

## Bölüm 23 — Sabotaj envanteri

- Uygulanan bozma denemeleri OS envanterine işlendi. Tekrar
  çalıştırma aracı değişikliği ayrı Git çalışma ağacında
  sayıyor ve her kapıda beklenen davranış hatasını arıyor.
