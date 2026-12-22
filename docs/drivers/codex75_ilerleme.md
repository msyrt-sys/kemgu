# Dalga 75 · H5

Taban c7003b90, görev 3c985914. Kök Makefile doğrudan tam takımı
seçtiğinden yalnız include bağlantısı ayrı hazırlık commit’i 58c6c99c
oldu. Kayıt ve seçici kapıları geçti. İlk seçimin tabanı bu commit.

## B5 · Seri sayaçlar

Kabuk yardımı ve iki kılavuz ürünü yenilendi. İlk açılışta girdi
yokken ana döngüye dönülmediği görüldü. Ortak bekleme yolunda da
örnek alınıyor. Heap hesabı ayırıcı kilidi altında, yazım kilit
dışında ve tahsissiz. PXE konuğunda geçersiz altı aralık, yardım,
periyot ve durdurma sınandı. QMP, saati, serbest listeyi, süreç
tablosunu ve TCP sayaçlarını okuyor. Tık çarpanını 10 yerine 5
yapan ayrı çekirdek t=790 ms ile QMP karşılaştırmasında reddedildi.

Seçici 5 · 58c6c99c · 12 kapı · ilk rc=2, PCI16 henüz oluşmayan
kdl_runtime.o istedi. Nesne üretildikten sonra aynı seçim rc=0.
İki derleyicide boşta 878544 ve 944160 bayt. Koşucu alt testi skipped=1.

## B6 · Eşzamanlı yük

Kısa ve uzun kipler, ortak ağ ve eğim kodu, ölçütler için
[H5 deneyi](dayanim.md). İlk 22 turda 91 tam yankı ve EOF görüldü.
10 örneklik hareketli en düşük değer, tahliye anı iki örnek arasında
kalınca tabanı olduğundan yüksek gösterdi. 47 örneklik iki kayıtta
blok boyuna göre düzeltilmiş eğim 0, tur başına eklenen 80 bayt
ile 80 B/s çıktı. Isınmada hata, 33 MiB tepe, TCP'nin durması ve
kullanıcı eğimi mutasyonları da iki kayıtta reddedildi.

Canlı süreç ile QMP eşlemesi 8388608 bayt. Dilimler arasında çekirdek
tahsisi değişebildiğinden çekirdek sayılarını boşta iki kez ve yük
sonunda karşılaştırıyoruz. 34 saniyelik uzun kipte C 169, self 143
bağlantı kapattı. İkisinde de 34 süreç ve dosya turu, 35 örnek,
düzeltilmiş eğim 0, hata 0. Tepeler 1436032 ve 1501648 bayt.

Seçici 6 · 0f711e10 · 6 kapı · rc=0. Kısa kipte iki konukta da
32 tur, 134 bağlantı ve sıfır hata. Kart ve 316 köprü testi geçti.

## B7 · Ayırt edici deneyler

Geçici kaynaklar, kapatılmış çekirdek önbelleği ve yeni PXE imajları
kullanıldı. İki derleyicide de beşinci bağlantıda eksik yankı ve
silinmeyen dosyanın yeniden okunması beklenen kırmızıyı verdi.
sizinti kemgu beklenen kırmızı eğilim: cekirdek_heap tepe=1439264 eğim=3482.20 taban=118.92
sizinti codegen beklenen kırmızı eğilim: cekirdek_heap tepe=1504800 eğim=1789.82 taban=111.72

Üç tekrar, 300 saniye sınırı (tools/yuk/tekrar.py)

- calistir_x86_dayanim_kisa yok 1/1 rc=0 atlama=False 71.73s
- calistir_x86_dayanim_kisa yok 2/2 rc=0 atlama=False 69.28s
- calistir_x86_dayanim_kisa yok 3/3 rc=0 atlama=False 84.012s

Seçici 7 · 71b22efa · 5 kapı · rc=0.

## Ara tam takım

İlk bekleyiş 08.42'de başladı, kilit alınmadan kesildi. 08.58'de
19312e7a sürümünün bağımsız çalışma dizini aynı sıraya girdi.
Dal değişmedi. B8 ve sonraki değişiklikler bu ölçümü etkilemez.

22.12 09.28.55–10.27.31, 58 dk 36 sn, rc=2. Zaman raporunda
252 kapı, tek kırmızı calistir_kem_os_arm. Kayıt tablosunda 20
bağımlı kapı eksik, 19 şemsiye. Ayrı dizinin uzun adı yüzünden
QMP soket ön denetimi 109 > 107 bayt verdi. Çalışma dizinini
build/a olarak kısaltınca aynı B7 kaynağıyla kapı tek başına
rc=0, KEMGU KEM-OS OK. Kod ve eşikler değişmedi.
H5 iki derleyicide de 32 tur, 33 örnek, C 151 ve self 145 TCP
kapanışı, düzeltilmiş eğim 0. Yeni geçici dizin 0.

## B8 · Kayıt ve istemci

Kesintiden kalan sekiz birim testi ve araçları inceledim. SOL parçaları,
ham seri, her iki yığında artış, tepe, ısınma, saat ve TCP gerilemesi,
eksik satır, zorunlu argümanlar ve doğru/eksik yerel yankı sınandı.
Mutasyon denetimi son satırın LF koşulunu kaldırınca test_yarim kırmızı.

Seçici 8 · 19312e7a · 6 kapı · rc=0.

## C9 · G6 açılış kaydı

Sekiz beklenen desen ve bir yasak desen. QEMU'da NVMe ve AHCI port
0 da gözlendi, dört donanım kuralı G6'ya özgü. Ham seri ve parçalı
SOL ile dört yeni test geçti. Her zorunlu satır tek tek çıkarıldı,
beş yasak ifade ayrı ayrı sınandı. Mutasyon denetiminde yasak satır
kaydını kapatınca test_yasak kırmızı oldu.

Seçici 9 · 18cd07ea · 6 kapı · rc=0.

## C10 · PXE kapısı

Disksiz PXE konuğu KABUK HATA disk bulunamadi üretiyordu. Yasak
deseni değiştirmeden build altında boş GPT/FAT32 NVMe imajı taktım.
İş yükü /mnt/agram üzerinde. Her iki derleyicide dört ortak işaret,
sıfır yasak satır, dört açık atlama. Mutasyon denetiminde RAMDISK
satırını silen ve PANIK: ekleyen kopyalar ayrı ayrı reddedildi.
İki konukta da 32 tur, 33 örnek, 128 kapanış, düzeltilmiş eğim 0.

Seçici 10 · 490b2d18 · 5 kapı · rc=0.

## D11 · Türkçe Q

USB boot raporu hid_set1 ile tarama koduna çevriliyor, karakteri iki
yolda da drivers/ps2/klavye_tr.kem seçiyor. Yeni tablo gerekmedi.
Klavye16 içinde her tuşun basma ve bırakma olayı QMP input-send-event
ile gönderiliyor. Dikey çizginin komut borusu olarak yorumlanmasını
önlemek için oku x ve echo $x kullanıldı. Aygıt seçimi konuk belleğinden,
tam UTF-8 yankı seriden ve tüm ekran Python PSF modeliyle ölçüldü.
Mutasyon denetiminde geçici KL_TR_DUZ hücresi ğ yerine g verdi.
C ve self için ayrı derlenen imajlarda PS/2 ve USB dördü de güşıöç
çıktısını reddetti. Normal imajda iki yol da ğüşıöç ĞÜŞİÖÇ iİıI
ve on AltGr işaretini doğru verdi.

Seçici 11 · 5a1486e8 · 3 kapı · rc=0.

## E12 · Kapsam ve teslim hazırlığı

Kök Makefile için H5 include kaydı ve iki harita parçası ile uzun
kapı istisnası ilk lint denemesinde kapsam dışında sayıldı. Dalga 43
envanterine 3c985914 ile sabitlenmiş görev kaydını ve A'nın beş
korunan yolunu ekledim. İlk görev commit'ine dönüş ve sekiz korunan
yol örneği mutasyon denetiminde reddedildi.

Seçici 12 · 5ba41363 · 3 kapı · rc=0.

## Ek 1 · G56 çıkar-tak

İkinci turda TCP sürerken 1.1 portundaki klavye çıkarılıyor. QEMU
ağacı ve konuk HID seçimi eşleşince seri komut sınanıyor. Yeniden
takılan klavyenin ilk komutunda her basma ve bırakma raporunun
tüketildiği ve yankı doğrulandı. İlk ölçümde yankı doğrudan satır
başındaydı. Önünde fazladan satır sonu istemeden tam satırı arıyorum.
C 161 ve self 135 bağlantı, ikisi de 32 tur, taban eğimi 0.
Mutasyon denetiminde aynı porta USB disk takıldığında beklenen
klavye yerine sınıf 8 görüldü ve kapı reddetti.

Seçici ek1 · 31d9495a · 3 kapı · rc=0.

## Ek 2 · Önceki G6 günlüğüyle karşılaştırma

Ham ve SOL kayıtlarının boş olmayan alınan satırları karşılaştırılıyor.
Yinelenen satır ve sıralama fark sayılmıyor. Önceki kayıtta da olan
panik yine reddediliyor. Beş kapı testi geçti. Mutasyon denetiminde
yeni satırlar için farkın yönü ters çevrilince test_fark kırmızı.

Seçici ek2 · 2afd8c0e · 4 kapı · rc=0. Son kısa koşuda iki
derleyici de 135 kapanış ve 32 tur doğruladı. İki USB geçişi geçti.

## Son tam takım

22.12 10.28, güncel origin/main c7003b90 ile git merge origin/main
çalıştırıldı. Dal zaten günceldi. İkinci ve son takım için
`make -j10 --output-sync=target test_tumu_olcum` kullanılıyor.

22.12 11.24.44–12.19.34, bdc19fd4, 54 dk 49 sn, rc=0. Zaman
raporunda 273 kapı, kapılar tablosunda 274 sıfır kod ve 19 şemsiye.
Eksik ya da hatalı kapı yok. Ara takımın 20 eksik kapısı ve
calistir_kem_os_arm geçti. Yeni geçici dizin 0. Koşucu birim
testlerinde skipped=1, H5 kapılarında atlama yok.

- Kısa kapı 65,29 sn. C 135 ve self 138 kapanış, 32 tur, 33 örnek,
  hata 0. Çekirdek tepeleri 1633056 ve 1698672 bayt. Düzeltilmiş
  eğimler 0. İki USB geçişi ve dört Türkçe Q seri ve piksel deneyi geçti.
- Kilit beklerken ana dala #510 girdi. Takım bitince b7a52a0a ile
  ikinci birleşim 5ee1bc02. İki üretilmiş harita yeniden üretildi.
  A dosyaları ana dalla aynı. Kök Makefile seçimi tam takıma
  götürdüğü için üçüncü tam takım çalıştırılmadı.
- Birleşim sonrası kayıt, yüzey, kapsam, bütçe, seçici, x86 ve
  ARM yığın kapıları, H5 kısa ve G6 günlük kapıları rc=0. C 132
  ve self 166 kapanış, iki USB geçişi, dört ortak açılış işareti,
  G6'ya özgü dört kuralın sayılı atlaması, 13 günlük testi geçti.
