# Dalga 284 · H5 · Hızlandırılmış iş günü

ARM64 ve x86_64 üzerinde birer oturumda 300 aç-kapa, 100 kayıt, 100 sayfa, 50 indirme ve 1.000 komut geçti.
Tarayıcının genel bölgede bıraktığı 68.648 ve 71.848 baytlık artışı C284-001 giderdi.
Her yüzde birde masaüstü belleği, süreç, tanıtıcı, sahipli soket ve pencere sayıları sabit kaldı.
Ölçülen kullanıcı komutu toplamı ARM64'te %36,00 ve x86_64'te %36,11 azaldı.
Son saatte tuş başına komut sayısı sabit, ortanca süre ARM64'te daha yüksek, x86_64'te fark %1'in altında.

## Ölçüm düzeni

Görev commit'i 61f992328, onun ebeveyni f577e24ab. Tek vCPU, TCG,
1280×800, tek oturum, her deneyde yeni disk. Masaüstünde zaten açık
olan terminale dönülünce bir dilim biter. İki tam ısınma dilimi, ölçülen
100 dilime eklenir. İlk örnek açık FAT dosyası ve UDP soketiyle tanıtıcı
sayacını sınar. İkinci ısınma sonu %0'dır. Her dilimde şu işlemler yapılır.

- Düzenleyicide ayrı bir belge açılır. Bir harf ve Ctrl+S ile
  `not` → `anot` yazılır. Alt+F4 ile kapanır.
- Aynı yuva tarayıcıya verilir. Her seferinde ayrı bir HTTP yolundan
  gelen başlık doğrulanır ve pencere kapatılır.
- Yeni terminalde beş kez `pwd` ve beş kez `echo gun` sırayla çalışır.
  Tek harf, kalan metni yapıştırma ve Enter ayrı olaylardır. Sayım,
  komutun gerçek dağıtıcıdan dönüşünde yapılır. Çift numaralı dilimlerde
  ayrıca `indir` çocuğu çalışır. Sonra terminal kapanır.

Toplam 300 pencere açılıp kapatılır. 100 kayıt, 100 sayfa, 50 ikili
indirme ve 1.000 yerleşik komut vardır. Isınmayla birlikte beklenen
153 HTTP isteğinin sırası, kapanmış imajdaki 102 belge ve 51 indirmenin
her baytı ayrıca denetlenir. QEMU kullanıcı ağı kısıtlıdır. Sanal
HTTP adresi yalnız 127.0.0.1 üzerinde o koşuya ayrılan porta yönelir.
Başlatma Dalga 135 kancasını, sayfa geçişi `web_git` yolunu kullanır.
Zamanlayıcı yenilemeleri ve bildirimler kapalıdır. Test girdilerinin
dizgileri %0'dan önce üretilir. İlk araçta ölçüme karışan 459.040 bayt
ürün bulgusu sayılmadı.

## Önce ve sonra

[C284-001](codex284_yamalar/C284-001.md) isteğin URL ve komut
geçicilerini, geçmiş doğrulamasını ve kapanıştaki boş diziyi ayırır.
İstek için geçici bölge, doğrulama için sayfanın bölgesi kullanıldı.
Boş iz dizisi pencereyle birlikte kuruluyor.

| Mimari ve sayaç (bayt) | Taban %0 | Taban %100 | Son %0 ve her kapanış |
|---|---:|---:|---:|
| ARM64 dolu | 1.244.320 | 1.309.904 | 1.178.736 |
| ARM64 genel bölge | 418.936 | 487.584 | 418.544 |
| x86_64 dolu | 1.408.160 | 1.473.744 | 1.342.576 |
| x86_64 genel bölge | 419.048 | 490.896 | 418.592 |

[Örnekler](codex284_ornekler.tsv) aynı sırada iki mimariyi ve
iki sürümü içerir. Dolu bayt, yığın ayırıcısının ilerlediği alandan
serbest liste çıkarılarak bulunur. Genel bölgenin kullanılan kısmı
bunun içindedir, iki sayı toplanmaz. QMP bekleme noktasında okur.
ARM64 AEL kaydı ve x86_64 dilim tablosu tek kullanıcı sürecini
doğrular. PC'de tanıtıcı tablolarının adresleri deneme için üretilen
çekirdek kopyasında açılışta yazdırılır. Standart akışlar hariçtir.
Her kapanışta bir süreç, sıfır tanıtıcı, sıfır sahipli soket ve bir
pencere kalır.

## Çekirdek ve fiziksel sayfalar

ARM64'te tüm TCP kayıtlarını sayınca 2–23 yuva görünür. Bağlantı
kapatılırken FIN ve TIME_WAIT süresince süreçten ayrılmış kayıtlar
iki halka tutabilir. Dolu çekirdek belleği kayıt başına yaklaşık
131.184 bayt oynar. %0 ve %100'de masaüstü açıkken havuz boşalana
kadar bekleyip yeniden ölçünce iki uçta da sıfır kayıt ve 3.803.856
bayt bulundu. Bu bekleme son deneyde eklendi. Tablodaki yüzdelik
örnekler bekleme öncesidir.

ARM64'te serbest çerçeve 2.768'den 2.760'a indi ve %14'ten itibaren
sabit kaldı. Tek sürecin ilk dokunuşta eşlenen yığın sayfaları,
ayırıcı blokları serbest kalsa da eşlenmiş kalır. Her örnekte süreç
sayfaları + 9 sayfa tablosu + serbest çerçeveler = 3.584.
Çıkışta 3.584'ü de serbest ve soket havuzu boştu.
x86_64'te temiz çocuk bloğu yeniden kullanılabildiği için Dalga 100
yöntemiyle geçerli önbellek varsa 3.594 çerçeve kullanılabilire eklenir.
Toplam 37.087, çekirdek 3.375.872 bayt ve ham soket sıfır kaldı.
Çekirdek ayırıcısında değişiklik yapılmadı.

## İlk ve son saat

İş miktarı eşit sekiz parçaya bölündü. Her tuşun 500 tekil olayından
ilk 62 ve son 62 karşılaştırıldı. Birim µs. Her hücrede en az,
ortanca ve 95. yüzdelik sırasıyla verildi. Son sütun her iki saatteki
ortanca kullanıcı komutu sayısıdır.

| Mimari | Tuş | İlk saat | Son saat | Komut |
|---|---|---:|---:|---:|
| ARM64 | p | 250 / 351 / 554 | 390 / 443 / 598 | 236.819 |
| ARM64 | e | 257 / 348 / 439 | 367 / 427 / 574 | 234.364 |
| x86_64 | p | 456 / 519 / 805 | 471 / 523 / 770 | 239.616 |
| x86_64 | e | 457 / 503 / 645 | 464 / 507 / 660 | 237.408 |

ARM64'te son saatte ortanca gecikme sırasıyla %26,5 ve %22,5 arttı.
Tabanda da artış vardı (483 → 530 ve 456 → 509 µs). Sabit komut sayısı
gecikme eşitliğini kanıtlamıyor. Paylaşımlı konakta bunun ne kadarının
konuktan geldiği ayrıştırılamadı. x86_64'te ortanca farklar %1'in altında.

## Üç tur

Ölçüm, olay hazırlığı sonrasından sonraki olay bekleme noktasına kadar
sürer. Tuş ölçümüne çizim girer. Yapıştırma ve Enter ayrı sayılır.
Dalga 207 aralığı, tek vCPU, işlemci 15, TCG, monoton konak saati.
Ölçülen 4.000 olayın toplam kullanıcı komutu üzerinden sıralama yapıldı.

| İş | ARM64 taban → son | x86_64 taban → son |
|---|---:|---:|
| Komut ve Enter | 3.853.613.023 → 832.808.364 | 4.134.309.737 → 868.686.488 |
| Tarayıcı aç | 1.177.178.012 → 1.065.818.794 | 1.249.352.376 → 1.132.707.474 |
| Belge aç | 649.874.720 → 650.998.407 | 710.926.011 → 713.191.529 |
| Sayfa isteği | 343.300.240 → 270.745.595 | 370.825.291 → 293.078.385 |
| Tüm olaylar | 8.875.621.809 → 5.680.589.783 | 9.561.383.600 → 6.108.832.990 |

1. Bellek yamasından sonra ARM64'te en pahalı üç iş sırasıyla
   3.855.007.644, 1.177.184.220 ve 650.553.045 komuttu.
2. Terminal Enter yolunda hücre farkları, önceki ve yeni istem satırları
   çizildi. Seçim, geçmiş, çocuk ve hata kutusu için tam çizim korundu.
   Tarayıcının varsayılan zemindeki boş satır sonları atlandı. İlk iki
   toplam 832.806.424 ve 1.065.819.400 oldu. Yeniden kullanılan pencereyi
   geç temizleme denemesi belge açılışını 655.973.491'e çıkardı, elendi.
3. Bu üç işte 8×8 karelerin satırını dört sözcüğün farkını birleştirerek
   karşılaştırma denendi. ARM64 toplamları aynı iş sırasıyla 833.911.232,
   1.067.846.460 ve 651.766.963 oldu. %3 eşiğini geçen ek kazanç yoktu.
   Deneme çıkarıldı. Kalan iki değişiklik iki mimaride yeniden ölçüldü.

## Kapı ve tekrar

ARM imajını üreten önkoşul dahil aşağıdaki make çağrısı yeterli.
Kısa kapıda 60 saniyelik sınır iş günü betiği içindir.
Uzun ölçüm ve piksel deneyi ayrıca çağrılır. Her QEMU koşusunun
üst sınırı 20 dakikadır. x86_64 için depo araçlarının kullandığı
başlangıç nesneleri de gerekir.

```sh
/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_uzun284
/home/msyrt/sinirli.sh make -j1 build/bm_x86_{start,kesme,gorev,uart,yazdir,panik}.o
export KEMGU_ELF_ONBELLEK=1 KEMGU_HIZLANDIRICI=tcg
/home/msyrt/sinirli.sh taskset -c 15 python3 -Bu tests/uzun284/gun.py --tam
/home/msyrt/sinirli.sh taskset -c 15 python3 -Bu tests/uzun284/gun.py --tam --x86
/home/msyrt/sinirli.sh taskset -c 15 python3 -Bu tests/uzun284/piksel.py
```

Kısa kapı iki ısınmadan sonra dört dilim ölçer. Tabanı yeniden
derleyince ilk dilimde 272 bayt artışla kırmızı olur. Son örneğe
bakmakla yetinen bir kapının kaçıracağı ara sıçramalar, açık dosya
ve UDP kontrolü, sıra kaybı, tutarsız bellek, geç kapanan soket
ve çekirdek artışı dahil 14 bozma ayrıca sınanır. Uzun ölçüm eksik
işaret, durmuş saat ve durmuş komut sayacını reddeder. Piksel deneyi
ilk tarayıcı görüntüsünü, yüklenmiş sayfayı ve on Enter sonrasını,
satır sonu kısaltması ve kare izi kapalı tam çizimle karşılaştırır.
Tek renk kanalındaki bir bit değişikliği de reddedilir.

## Kalanlar

Bu deney sekiz saatlik iş miktarını hızlandırır. Gerçek sekiz saat
bekleme, birden çok eşzamanlı kullanıcı, karmaşık sayfalar, fiziksel
klavye ve ekran gecikmesi kapsam dışıdır. QEMU çeviri bloklarının
komut sayısı kullanıcı ELF adres aralığındadır. Aynı aralıkta çalışan
çocuk bu sayıya girebilir. Çekirdek komutları bu sayıya girmez.
Süreler konak yükü, TCG, sistem çağrıları ve kesmelerden etkilenir.
