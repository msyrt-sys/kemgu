# Dalga 254 ilerlemesi

30 Aralık, TSİ. Başlangıç 19.19, dal codex/dalga254, taban h0/k120
(973a9b0c1), görev 642fa0b62. Tek QEMU, make -j1. Bölüm sonlarında
`python3 -B tools/kapi/kapi_secici.py --taban h0/k120` ön denetimi.
Paralel koşum eki gereği tam, geniş ve dayanıklılık takımları yok.
Ham günlükler yerel build/d254 altında.

1. 19.24 · masa231_boy ve calistir_kem_os_arm geçti. Üretim ELF
   ARM 1352496, PC 1547744. İlk ölçümde “iş” için yanlış UTF-8 uzunluğu
   ve FAT kısa ad varsayımı vardı. Python ile saydım ve dizini gerçek
   adlarla okudum. ARM TCG'de 26/31, 28,75 sn, QEMU 1,65 sn. Eksikler
   F3 ilerleme ve başa sarma, Ctrl+Sol, Ctrl+Shift+Z ve çoklu taşıma.
   Sarma başlangıcını önceki F3'ten bağımsız kılmak için Ctrl+End ekledim.
   Seçim test_tumu, çalıştırılmadı.

2. 19.25 · Düzenleyici 22/22, tüm senaryolar 30/31. F3, Ctrl+Sol
   ve Ctrl+Shift+Z için önceki kaynakta dört ret vardı. CTRL+Y,
   Ctrl+G, 8192 satırlık belge, Ctrl+H, Alt+F4 ve FAT karşılaştırması
   geçti. Kalan tek ret çoklu taşıma. Seçim test_tumu.

3. 19.27 · 31/31 ARM, 28,39 sn. Önceki sürümde tek ret çoklu
   taşıma. Shift aralığı, Ctrl+A, F5/F6 ve Delete için ön denetim,
   yinelenen hedef kontrolü ve hata mesajları eklendi. F6 tek dosyada
   yeniden adlandırma ve taşıma işini zaten yapıyordu. Seçim test_tumu.

4. 19.30 · 37/41 önce. F düzeninde ğ silmeyi onayladı, H ve E
   işlenmedi. Kararı Unicode harfine bağladım. Klavye testi artık Türkçe
   Q'da 12 vuruşu QMP virtio üzerinden yazıp FAT'tan okuyor. F düzeninde
   set 1 ve Unicode çiftleri doğrudan olay kuyruğu girişinde sınanıyor.
   İlk H denemesinde ikinci Esc oturumdan çıkış isteği oluşturdu.
   Gereksiz ikinci iptali kaldırdım. Seçim varken Esc'nin oturumdan önce
   aralığı iptal etmesini sağladım. 42/42, 29,10 sn. Seçim test_tumu.

5. 19.34 · 42 senaryo, 4 istemin ve 2 seçili adın PSF pikselleri,
   kapanan FAT'ta 5 dizin doğrulandı. boz.py altı klavye bozmasını
   birlikte, yazım öncesi çakışma denetimini ayrı reddetti. İlk
   denemede kısmi taşıma sonraki diziyi bozup oturumu kapattı. İkinci
   koşum o deneyi 33. adımda bitirdi, tek ret on_kontrol. --olc ile
   42 komut ölçümü alındı. Seçici harita kaydından önce test_tumu.

6. 19.34 · calistir_masa254 ARM şemsiyesinde 60 sn sınırıyla
   kayıtlı. Hazır çekirdek ve önbellekle 4 sn, soğuk betik 29,38 sn.
   42/42 ve FAT, atlama yok.

Ek tur 2. 19.35 · 13 hedef seçildi. ARM ve PC şemsiyeleri nedeniyle
paralel koşum eki uyarınca yalnız istenen kapılar çalıştırılıyor.
Dosyalar'da açık istemin çubuğunu tazeleme ile taşıma 113537408 →
22752609, çoklu taşıma 76898009 → 30498688, ad değiştirme 62022001 →
21582179 kullanıcı komutu. calistir_masa254 27 sn, 42/42 ve FAT.

Ek tur 3. 19.36 · Düzenleyici istemi için aynı yöntem. Tümünü
değiştir 47628023 → 14514361, tek değiştir 47535186 → 14421524,
8192. satıra git 33396979 → 14037326. calistir_masa254 28 sn, 42/42,
6 piksel bölgesi ve FAT. Aynı 13 hedef seçildi.

19.45 · Son sürümde `/home/msyrt/sinirli.sh python3 -B tests/masa254/boz.py`
94 sn. Üç ayrı geçici ELF'te sekiz bozma. Metin satırına ulaşmayan
bir piksellik yeniden çizim, PSF denetiminde “Bul: çığ” ile reddedildi.
Altı klavye bozması için beklenen altı ret ve bunlara bağlı altı ek ret,
ön kontrol kaldırıldığında 33 adımda yalnız on_kontrol reddi.
Geçici dizinler kapandı. Kaynak ve imajı farklı olan derlemeleri
önbellek anahtarları ayırdı.

## Kapanış

Tüm make çağrıları tek işli. Sürücü hedeflerinde
`-f Makefile -f tests/drivers/Makefile.drivers`, ilk ARM doğrulamasından sonra
`D84_ARM_HAZIR=1`. İlk kapanış denetiminde üretim kaynağı 6e2ae9eb2.
Aşağıdaki hedeflerin tamamı rc 0, atlama yok.

| Hedef | sn | Gözlem |
|---|---:|---|
| calistir_masa254 | 28 | ARM TCG 42/42, virtio, PSF ve FAT |
| masa231_boy | 46 | ARM 1360824, x86 1547816, artış 8328 / 72 bayt |
| calistir_masa248 | 58 | 7 ölçüm, 1000 kapanış, 27 bozma, dolu 1188544, tepe 1844864 |
| calistir_masa231 | 30 | 12 ekran, 36 eşik bozması, 10000 ekran dizisi |
| calistir_x86_masa100 | 97 | Terminal, Dosyalar, Düzenle, resim, ayar, izleyici ve FAT |
| calistir_masa139 | 101 | 21 ARM adımı, 144 GOP karesi, 68 tek piksel bozması |
| dalga43-kilit | 60 | Kilit bekleme süresi 3131 konuk tiki |
| calistir_chatgpt_kopru | 58 | Kart ve 323 test |

Belge aracı yalnız kökte ve belgeler/ altında .md sayıyor. Bu nedenle
codex254_belgeler.tsv yalnız başlıktan oluşuyor. Yeni belgeler
[bulgular](../../docs/drivers/codex254_bulgular.md) ile
[C254-001](../../docs/drivers/codex254_yamalar/C254-001.md).

### Eski bozma denetimleriyle uyum

19.46 ön denetiminde 158 envanteri ve yüzey haritası bayat çıktı.
Ayrıca Dalga 100'ün iki kaynak eşleşmesi kaybolmuştu. Oturum
bölgesindeki özgün tek dosya yazma yolunu geri getirdim. Toplu işlem
kaynak ve klasör denetiminden sonra aynı yola giriyor. Mevcut
testlere dokunmadım. 19.47 calistir_masa254 27 sn, 42/42 geçti.

19.50 · `tests/qemu/sabotaj100.py --onarim build/codegen --deney klasor cakisma`
Dalga 100 konak çağrısıyla iki ayrı x86 QEMU'da beklenen iki kırmızıyı
üretti. “İşlem tamamlandı” (120,608) ve “Hedef zaten var” (336,326).
Üretim boyutları değişmedi.

### Teslim doğrulaması

31f0a5a58 üzerinde tekrarlar, tümü rc 0. masa231_boy 24 sn,
calistir_x86_masa100 63 sn, calistir_masa248 42 sn, calistir_masa231
25 sn, calistir_masa139 89 sn ve dalga43-kilit 58 sn (3129 tik).
Son --olc koşumu 25,79 sn, 42/42 ve FAT. Toplam 473136961 komut.
Altı klavye, bir ön kontrol ve bir istem çizimi bozması boz.py ile
son kaynakta da yakalandı (74,63 sn). Tüm imajlar geçiciydi.

Yenileme öncesi ve sonrasında kayıt, 178, kapsam, belge ve tarif
denetimleri geçti. Sonunda birer kez `python3 -B tools/sabotaj/denetle.py --yaz`
ve `make -j1 uretilenler_yenile` kullanıldı. Yüzey haritasında 479 → 480
kapı. Envanter 1139 → 1145, statik olarak çözülemeyen 410 → 416.
Altı aday senaryo kaynağını hazırlayan dolaylı Python dönüşümleri.
Kalıplar çalışma anında tek eşleşme, sıra ve sonuç ile sınanıyor.

| Son denetim | sn | Sonuç |
|---|---:|---|
| calistir_sabotaj158 | 2 | 23 test, 1145 kayıt, 0 hata. Geniş takım ölçüm yaşı bilinmiyor uyarısı |
| calistir_kapi_kayit | 2 | 1276 canlı satır, 1058 kapı |
| calistir_kapi178 | 3 | Seçici testleri ve dört bozma |
| calistir_kapi_kapsam | 1 | 631/631 |
| calistir_uretilenler | 7 | 65 güncel |
| calistir_belge_baglari | 1 | 160 belge |
| calistir_tarif_tasinabilir | <1 | 221 dosya |
| lint | 8 | geçti |

İstenen 15 hedef ve ek boyut ölçümü geçti. Atlanan hedef yok.
Seçicinin çalıştırma kipiyle şemsiyelere girilmedi. Tam, geniş ve
dayanıklılık takımları paralel koşum eki uyarınca çalıştırılmadı.
`git diff --check h0/k120` temiz, görev commit'ine göre 11 yol kapsamda.
Görev dosyası değişmedi. Tablolar tek ayrı commit'te. Dal aynı, push,
birleştirme ve PR yok.
