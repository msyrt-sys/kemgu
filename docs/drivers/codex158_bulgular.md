# Dalga 158 · Bozma sınamalarının geçerliliği ve geniş takım

Taban `2d5dcf25a`. Çalışma yerel. Tam takım, geniş takım ve dayanıklılık takımı başlatılmadı. Yeni kapı `test_tumu` önkoşulu olarak kayıtlı. Geniş takımdan taşınan hedef yok.

## 1–2 · Kaynak kalıpları

[Envanter](codex158_envanter.tsv) 173 dosyadan 790 kayıt içeriyor. 720 kayıtta iki metin ve kaynak adedi doğrulandı. 70 kayıtta çözülemeyen kısım son sütunda açıklanıyor.

| Durum | Adet | Denetim |
|---|---:|---|
| Tam | 720 | Eski metin beklenen sayıda, yeni metin farklı |
| Yeni değer çalışma anına bağlı | 20 | Kaynaktaki eşleşme sayılır. Son değer konuk, sayaç, dosya yolu veya port seçimine bağlı |
| Üretilen hedef | 11 | LLVM çıktısı, modül arayüzü veya çalışma anında üretilen dosya gerekiyor |
| Eski sarmalayıcı | 2 | C158-001 açık |
| Belirsiz ekleme noktası | 1 | C158-002 açık |
| Aday satır | 36 | Kaynak üreteci veya dolaylı işlem. Sınama sayısı olarak yorumlanamaz |

`tools/sabotaj/envanter.py` içindeki `listele()` ortak giriş noktası. Python verileri sözdizimi ağacından, gömülü Python ve kabuk işlemleri kendi betiklerinden, Make tarifleri depo veritabanından okunur. Birleşik kaynaklar üretim tarifinin girdilerinden bellekte kurulur. Dalga 28, 49, 101, 107, 108, 110, 127, 135, 140, 142 ve 151 için sınamanın metin hazırlayıcısı kullanılır. Yazma, derleme ve konuk çağrısından önce metin alınır. Dört konsol ızgarası, üç kesinti adımı ve dört kitap dosyası için değerler sınama döngülerinden hesaplanır. Aynı kaynak üzerinde birbiri ardına yapılan değişiklikler için `hazırlanmış` satırı, işlemin eline geçen metne aittir.

Satır numarası sınamadaki tabloyu veya çağrıyı gösterir. Metin alanlarında sekme ve satır sonu JSON biçiminde kaçırılır. 400 karakteri aşan yeni değerlerde ilk 120 karakter, uzunluk ve tam metnin SHA-256 özeti saklanır. Eski kalıp tam yazılır. `sayıyor` sınamanın kendi kontrolüdür. `elle→` öneki, elle başlatılan bozmanın hangi kapının sonucunu izlediğini gösterir. Bir kapıyı çağırmak bozmanın da o takıma katıldığı anlamına gelmez.

`tarama.py` eşlemesi olmayan Python, kabuk ve Make dosyalarını da tarar. Bir aday eklendiğinde tablo farkı kapıyı düşürür. Bu sezgisel tarama serbest biçimli her üretecin bütün dallarını kanıtlamaz. Yeni bir kaynak düzenleyicisini eklerken kendi tablosunu veya kaynak hazırlayıcısını `listele()` üzerinden bağlayın. Yenileme için `python3 -B tools/sabotaj/denetle.py --yaz` kullanın ve oluşan farkı inceleyin.

## 3 · Bayat kalıplar

İlk 469 kayıtta 16 eksik ve birden çok eşleşen bir kalıp bulundu. 15'i düzeltildi. Ek taramada Dalga 49'un FAT kancası da düzeltildi. 100 ve 107'nin menü düzeltmeleri tabanda vardı.

- 11 ve 14'te fare kuyruğu, UTF-8 geri adımı, adres alanı geçişi ve çerçeve iadesi güncel çağrılara taşındı.
- Süreç sınamalarında argüman sayısı, sıfırlama, yazma izni, yuva iadesi ve geçici eşitleme ele alındı.
- 24 ve 25'te ortak betik dalı, hub, klavye, indirme ve renk işlemleri güncellendi. Koşucunun bozuk metni de tek satırda beklediği denetlendi. Hub için genel dönüş satırı değişiklikten sonra 226 satırda eşleşiyordu.
- 49'da FAT kesintisi başarılı ham yazmanın hemen ardından ekleniyor. Önbellek güncellemesi korunuyor.
- 108'de iç değiştirme `av_ag_bekle` içinde iki kez uygulanmalı. Koşucu bu sayıyı da denetliyor.

**C158-001 açık.** `tests/drivers/kripto/dalga36_kripto_kahin.py` içindeki iki eski negatif vektör sınaması işlem gövdesini artık içermeyen genel sarmalayıcıyı okuyor. İki kalıp da sıfır eşleşiyor. Bu iki sınama düzeltilmedi ve yakalanmış sayılmadı. Şifreleme kodu ve sınama dosyası değişmedi.

**C158-002 açık.** `calistir_kural_sabotaj` sırasında ölçüm için işaretlenen derleyici kopyası T009, T012 ve T017 ile reddedildi. `build/codegen --check selfhost/codegen.kem` temiz kaynakta geçti. `tools/kural/isaretle.py` 610 tanı, 42 muafiyet ve 13 çalışma noktası hazırlıyor. 102. satırdaki alan araması iki eşleşmeden ilkini seçtiği için sayaç HamAgac içine ekleniyor. Kullanım ve ilk değer Ayr içinde. Envanter iki eşleşmeyi belirsiz olarak sayar. Derleyici ve işaretleme betiği değiştirilmedi.

## 4–5 · Beklenen neden ve hızlı kapı

Fare, APIC ve FADT için üç temiz ve üç bozuk sürücü kopyası `build/` altında karşılaştırıldı. Fare sınaması kendi çalıştırma satırında çıkış kodu 1 ve `BASARISIZ senkron`, diğer ikisi ilgili dosya için 2 üretti. Yanlış dosya, bağlama hatası ve farklı çıkış kodu kabul edilmez. Dalga 4'ün elle kullanılan betiğinde son argüman beklenen program çıkış kodudur. Dalga 11'de çift hata, ekran farkı ve seri bekleme aşımı için ayrı kanıt aranır.

`build/d158/k11` altında çalışma zamanı ve koşucunun kopyasıyla üç temiz kip de geçti. Bozma sırasında istisna koşucusu en sona tanı dizinini yazıyor. Önceki satırdaki hata incelendi. Çift hata sırasında seri kayıtta yalnız K11_BOOT varken QEMU kapanıyor (10/10). Dizi sınırı döngüsünde aynı seri kayıtla konuk canlı kalıyor (1/1). Ekran deneyinde 786.432 piksel farklı (1/1). Üç kip de diğer iki kipin hata iletisini reddediyor.

`build/codegen --check --mimari x86_64-none` temiz birleşik kaynak ve 30 değiştirilmiş kopyada geçti. Tip denetimi QEMU'da aynı davranışın gözlendiği anlamına gelmez. Üretim ağacına yazan eski elle çalıştırma betikleri yerinde yürütülmedi. Dört farklı ızgara için üretilen konsol sınamaları da geçti.

`make -j1 calistir_sabotaj158` silinen, yinelenen, etkisiz, yanlış dosyaya yönelen ve okunamayan kalıpları, boş listeyi ve bozuk satırın tekilliğini sınar. 107'nin gerçek menü kalıbının kaldırıldığı geçici kopya reddedildi. Kapının süreç izinde QEMU çağrısı yok.

## 6 · G190 ve G191

[Geniş takım tablosu](codex158_genis.tsv) 147 temel, 188 masaüstü, 61 uygulama, 22 birim ve 13 doğrudan hedef içeriyor. Bu 431 bağımsız hedefin adına göre tam takımda birebir karşılığı yok. Ayrıca 8 kapı önkoşulu gösterildi. Beş ortak hedef ARM çekirdeği, kripto kontrolü, ARM SMP kuyruğu, standart kitaplık kontrolü ve üretilen dosyalar. Diğer üçü programlar, kural korpusu ve kural bozması.

Üç `calistir_surucu84_*` şemsiyesinin ve `d84_kopru` tarifinin altındaki işler ayrı sayıldı. Üst tarifler tekrar ölçülmedi. Kayıt denetimindeki 441 sayısı ile fark bundan kaynaklanıyor. Kayıt sayısı üç şemsiyeyi içeriyor ve `olcum104_iki_mimari` adını kapı olarak saymıyor (441 − 3 + 1 = 439). 22 birim hedefindeki 48 girdinin tamamı `calistir_chatgpt_kopru` listesinde de bulunuyor. `köprü_girdisi` sütunu ortak dosya sayısını ve hedefin o adımındaki toplam girdi sayısını verir. `d84_dogrula` kullanan 44 ek tarifte de girdiler köprüde. Bunlardan `dalga60-ag`, `dalga62-konak` ve `dalga63-konak` yalnız bu girdileri çalıştırıyor. Diğer 41 tarifin ayrıca konak veya konuk deneyi var. Köprü o deneyi kapsamıyor.

Tekil ölçümde `make -j1 -f Makefile -f tests/drivers/Makefile.drivers HEDEF` çağrıldı. Duvar süresi tekdüze saatle, tepe bellek GNU time %M ile KiB olarak ölçüldü. Bu değer en büyük süreç RSS değeridir, eşzamanlı tüm süreçlerin toplamı değildir. Önbellek açık, QEMU süreçleri ortak yerel kilitle sıraya kondu. Süre bağımlılıkları ve makinedeki yükü de içerir. Başarısız denemede süre hataya kadar geçen süredir.

`D120_*` sütunları [eski ölçümlere](codex120_genis.tsv) ait. 318 eski sürenin toplamı 18.784 saniye. Güncel süre ve bellek sütunlarına eski veri taşınmadı. Yerel kayıttan tablo üretmek için `python3 -B tools/sabotaj/genis.py --olcum build/d158/olc.tsv` kullanıldı. Başlıksız girdinin alanları hedef, dönüş kodu, saniye, KiB ve G191’in `tools/kosucu/genis109.py` içindeki ATLAMA kuralıyla sayılan kapı atlamalarıdır. Bir hedefin son denemesi geçerlidir. Girdi olmadan araç tablonun üyelik ve öneri tutarlılığını denetler.

Öneri için yerel eşik olarak 10 saniye ve 256 MiB seçildi. Hata veya atlama işareti görülen, ölçülmeyen, yalnız hazırlık yapan ya da köprüde zaten kapsanan hedefler önerilmedi. Adaylar için ikinci ölçüm ve aynı davranışı sınayan başka kapı olup olmadığı incelenmeli. Takım üyeliği kararı verilmedi.

### Tekil ölçüm sonuçları

İki saatlik sınır içinde 231 deneme toplam 7.005,33 saniye sürdü. Koşucu 7.160 saniyelik iç sınırdan önce en az 180 saniye kalmadığında yeni deney başlatmadı. Yedi tekrarın ilk denemeleri düşüldüğünde tabloda 6.925,945 saniye kalıyor. En yüksek değer `dalga62-konak` için 757.504 KiB. D120'de bulunmayan 121 hedef ölçüldü, eski süreli 103 hedef yeniden ölçüldü. 215 hedefte güncel değer yok. G6, AMT, M900 ve SOL adlarıyla eşleşen 10 hedef tedbiren dışarıda bırakıldı, kalanlar için süre bütçesi yetmedi. Eski süreler ayrı sütunlarda bulunuyor.

| Grup | Toplam | Geçti | Başarısız | Ölçülmedi | Aday |
|---|---:|---:|---:|---:|---:|
| Temel | 147 | 134 | 1 | 12 | 12 |
| Masaüstü | 188 | 22 | 14 | 152 | 3 |
| Uygulama | 61 | 21 | 0 | 40 | 4 |
| Birim | 22 | 22 | 0 | 0 | 0 |
| Doğrudan | 13 | 2 | 0 | 11 | 0 |
| Önkoşul | 8 | 7 | 1 | 0 | 1 |
| Toplam | 439 | 208 | 16 | 215 | 20 |

224 son denemede G191 kuralıyla kapı atlaması bulunmadı. 414 hedef geniş takımda bırakılmalı, 5 hedef zaten ortak. 20 aday arasında UART ve panik çapraz derlemeleri ile kısa konak sınamaları var. Bunlar için özellikle köprüde kullanılan girdiler ve tam takımın mevcut derleme önkoşulları gözden geçirilmeli. Tablodaki öneri ölçüm bütçesine göre ilk elemedir.

16 başarısız sonucun biri `calistir_dalga30_x86`. DHCP deneyi iki eşzamanlı konuk bekliyor. Tek konuk kilidi nedeniyle ikinci konuğun QMP bağlantısı zaman aşımına uğradı. Bu ölçüm ürün hakkında hüküm vermiyor. Bir diğer sonuç C158-002. Kalan 14 sonuç aşağıdaki 13 ekran uyuşmazlığı ve bir model hatası.

**C158-003 açık.** `dalga42-erisim` iki kez komut istemini (72, 92) konumunda beklerken durdu. `dalga45-masa-yardim` başlığı (72, 68) konumunda PNC_ODAK zemininde bekledi. İki hedefin kaydettiği 1280×800 `uygulama-hucre.ppm` kareleri aynı `uygulama_hucre` yordamıyla çevrimdışı denetlendi. İki karede de eski arama başarısız. Komut istemi (104, 128), Terminal 1 başlığı (104, 72) konumunda ODAK ile birebir eşleşti. Yalnız konumu değiştirmek başlık için yeterli olmadı. İlgili doğrulamalar `tests/qemu/dalga42_masaustu_kahin.py:997` ve `tests/qemu/dalga43_masaustu.py:1851` içinde. Bozma kalıbı içermeyen bu satırlara dokunulmadı. Sonraki adımların çalıştığı çıkarılamaz.

Aynı hata sınıfında ek kanıtlar aşağıda. Konuğun saklanan karelerinde, sınamanın PSF glifleri ve renk sabitleriyle üretilen 16 satırlık hücre dizisinin tamamı karşılaştırıldı. Eşleşen başlıklarda zemin PNC_ODAK yerine ODAK.

| Hedef | Beklenen metin | Sınamanın konumu | Karede eşleşen konum |
|---|---|---|---|
| dalga42-pano | Komut istemi | 72, 92 | 104, 128 |
| dalga45-notlar-markdown | Komut istemi | 72, 108 ve alttaki beş satır | 104, 128 ve 104, 144 |
| dalga45-arayuz | Ayarlar | 88, 76 | 120, 104 |
| dalga47-esp-kopya | Dosyalar | 88, 76 | 120, 104 |
| dalga48-duzenle | Düzenle | 88, 76 | 120, 104 |
| dalga52-arama | Komut istemi | 72, 92 | 104, 128 |
| dalga52-denetle | METIN/ | 168, 116 ve alttaki altı satır | 280, 240 |
| dalga52-baslangic | Komut istemi | 72, 92 | 104, 128 |
| dalga52-son-dosyalar | Komut istemi | 72, 92 | 104, 128 |
| dalga53-duzenle-ir | METIN/ | 168, 116 ve alttaki altı satır | 280, 240 |

`dalga45-doseme` içindeki üç kenar noktası 64, 64 başlangıçlı 272×160 pencerede kontrol ediliyor. Kaydedilen `pencere-koseleri.ppm` karesinde bu noktalarda okunan renkler 1057075, 2777241 ve 1517627. Aynı üç nokta `gorunum139.pencere` ile hesaplanan 96, 64 başlangıçlı 800×536 pencereye göre alındığında üçü de beklenen 7504794 değerini verdi.

**C158-004 açık.** `dalga42-uygulamalar` ekranı karşılaştırmadan durdu. `tests/qemu/dalga42_masaustu_kahin.py:1082` üç alanlı (1, 64, 64) pencereyi veriyor. `masa_model139.terminal` beş alan bekliyor. Aynı ValueError yalnız model çağrısıyla yeniden üretildi. `gorunum139.pencere(1280, 800)` çıktısı (1, 96, 64, 800, 536) ile model 3.072.000 bayt üretti. Bu satır da değişiklik kapsamı dışında.

## 7 · Son geniş koşumun yaşı

`python3 -B tools/sabotaj/yas.py` [kayıt defterini](codex158_son_genis.tsv) okur. Tam bir geniş koşum doğrulandıktan sonra tam Git kimliği, saat dilimli ISO 8601 bitiş zamanı ve `GEÇTİ` veya `KALDI` sekmeyle ayrılarak eklenir. Yeni kayıt zamanı öncekinden büyük olmalıdır. Araç kayıt commit'i ile çalışma ağacını karşılaştırır, izlenmeyen kaynakları da sayar. Kayıt yoksa yaş ve fark bilinmiyor. Tekil denemelerden toplu sonuç üretilmedi.

## 8 · G302

Dersin amacı sık karşılaşılan 15 farklı tanıyı, ilgili örneğin gerçekten ürettiği ret koduyla öğretmek. Tabandaki `bbd49adb0` bu ölçütü zaten sıralamadan ayırmış. Başlık ve ret kodu sırası aynı olmalı, her kod korpusta en az 25 kez görülmeli. 25 başka kod ilk 20'yi doldurduğunda ders geçti. Sayı 24'e düşünce, başlık yinelenince veya ret kodu değişince kontrol hata verdi. Kitabın 13 sınaması geçti. Mevcut kitap kaynağına dokunulmadı.

## 9 · Kapanış

`make -j1 test_secili TABAN=2d5dcf25a` ilk denemede iki eski haritayı buldu. Yenileme sonrası seçili 10 hedef 792,59 saniyede geçti. Köprü dil kartını ve 322 sınamayı doğruladı. Dalga 11'in yalıtılmış QEMU deneyi ayrıca çalıştırıldı. Son kanıt ve tablo güncellemeleri aşağıdaki kapılarla denetlendi.

| make -j1 hedefi | Süre (s) | Sonuç |
|---|---:|---|
| calistir_sabotaj158 | 3,42 | 23 sınama, 790 kayıt. 70 gerekçeli kısmi veya çözülemeyen kayıt, 0 yeni hata |
| calistir_kapi_kayit | 0,49 | 965 kapı, 94 gerekçeli istisna |
| calistir_kapi_kapsam | 2,08 | 631 çağrı kalıbı ve 631 giriş |
| calistir_kapi_butcesi | 7,09 | Geçti. Koşucuya ait 58 sınamadan biri shellcheck bulunmadığı için atlandı |
| calistir_uretilenler | 7,17 | 65 dosya güncel |
| lint | 2,64 | Geçti |

Ayrı `strace -f -qq -e trace=execve` izinde hızlı kapı 6,72 saniyede bitti. QEMU başlatma sayısı sıfır. `calistir_kitap` da geçti. Tam takım ve geniş takım için bu ölçümlerden geçiş sonucu çıkarılmadı. Kalan işler C158-001 ve C158-002'nin ayrıca ele alınması, ekran sınamalarının güncel görünüme göre doğrulanması ve ilk yetkili geniş takım sonucunun kaydedilmesi.
