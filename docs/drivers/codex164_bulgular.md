# Dalga 164 · Masaüstü ve sınama araçları

29 Aralık 2026 · H4 ve H1.6 · Taban `233e9be19` · Yerel x86_64 QEMU

## 1. Yerleşimin kaynağı ve C158-003

`1ef505b1e` ile gelen `masa_ilk_alan_hesapla` ekranı ve pencere sırasını kullanıyor. `masa_ortak` terminali, Dosyalar’ı, Düzenle’yi, Görüntüleyici’yi, Ayarlar’ı ve Görev yöneticisini seçiyor. `9ec07f39d` bu pencere türlerinde başlık, araç çubuğu ve metin alanını ortaklaştırdı. [H6 ölçümü](codex135_bulgular.md) 1280×800 ekranda 800×536 pencere ve 98×28 hücreyi kayda geçiriyor. Dolayısıyla eski 272×160 çerçeve beklentisi bu altı uygulamanın duvarlı oturumuna ait değil.

[Bağımsız model](../../tests/qemu/gorunum139.py) ilk pencerenin sol üstünü (96, 64) buluyor. Başlık 8 piksel, istem 64 piksel aşağıda. Sonraki pencerenin sol üstü (112, 96). Dosya adları disk sütunundan, düzenleyici metni yedi hücrelik numara payından sonra başlıyor. Başlık odağı, satır seçimi, kayıt uyarısı, döşemeden çıkış, ölçekli fare ve panel odağı ayrıca sınandı. Ekran dökümü yalnız farkı teşhis etmek için kullanıldı. Beklentiyi üreten yordamlar konuk pikseli okumuyor.

F7 tanısında numara ayracı dört karakterlik koddan sonraki iki boşluğun ikincisinden geçiyor. Sınama baştaki kodu, iki boşluğu, ayracın bir pikselini ve kaynak konumunu birlikte karşılaştırıyor. Ayraç yalnız boşluk üstündeyken bu denetime izin veriliyor.

## 2. C158-004 ve C160-001

GOP ve PNG aynı beş alanı kullanıyor (`no, x, y, en, boy`). Önceki komut satırları, çıktı ve güncel istem ayrı çiziliyor. PNG sınaması hem tam gövdeyi hem de canlı görev çubuğunu doğruluyor. PSF pencere modelinin eski üç alanlı girdisi alan sayısını belirten bir hata veriyor. Duvarsız terminalin ayrı `dalga33_pencere_kahin.kare` sözleşmesi korunuyor.

## 3. C160-002

`SeriKabuk` kurucusunu `SeriAkis` sınıfından devralıyor. İki çağrı da süreç ile okunabilir seri günlük akışını veriyor. Kısa deneyde 30 saniye hedef, 5 saniye örnek, 15 saniye kullanım ve 30 saniye masaüstü aralığı seçildi. İki kullanım ve bir masaüstü örneğinden sonra ACPI kapanışı ve FAT denetimi geçti. Bu ölçüm uzun dayanıklılık koşumu değildir.

## 4. C158-002 ve açık bulgu C164-001

İşaretleyici yorum ve dizgileri maskeleyip tek bir `Ayr` gövdesinde tam bir `hata_say: tam32;` alanı arıyor. Başka yapıdaki adaş alanı saymıyor. İlk değer ve alan ekleme noktalarının tekilliği ayrı ayrı zorunlu. Eski işaretlenmiş kopya T009, T012 ve T017 ile duruyordu. Yeni kopya derlendi. 22.037 tanı ve bağımlılık sonucu ile 2.506 IR sonucu bayt düzeyinde aynıydı.

**C164-001 açık.** İki işçiyle 672 noktanın 652’sinden iz geldi. 142.268 tekil deneyde 538 yakalanan, 63 gizli, 20 izsiz, 17 aynı ve 34 değişen nokta ölçüldü. Ardından `tools/kural/olc.py` ilk tablo karşılaştırmasında 473 farklı satır saptadı. [Sabit beklenti](../../tests/kural/noktalar.tsv) 641 kimlik içeriyor. `isaretle` çıktısının anahtarları ile ilk sütunun küme karşılaştırmasında 594 ortak, 78 yeni ve yalnız eski tabloda 47 kimlik var. Örneğin `4902395` yeni bir G003 noktası. Ortak kimliklerde de ateşleyen girdi sayısı değişebiliyor.

Bu, [95. dalganın](codex95_bulgular.md) sabit kabul tablosu. Son kayıt `9f9752cfe`. Görev kapsamı `tests/kural/` değişikliğine izin vermiyor. Karşılaştırma kaldırılmadı, tablo yenilenmedi ve sonraki çift, konum ve bozma adımlarına ulaşılamadı. İnceleme için tam ölçümü beklenen dosyaya dokunmadan çıkaran komut aşağıda.

```sh
python3 -B tools/kural/olc.py --is 2 --rapor build/olcum164.tsv
```

## 5. C158-001

İki eski olumsuz deney ortak gövdeyi testin geçici dizininde kullanıyor. Ürün ve standart kütüphane değişmedi. Önceden iki deney de konuk açılmadan kalıp sayımında duruyordu. Sonuç okuyucusu eksik, fazla ve yinelenen kayıtları reddediyor. Eksik satır olduğunda da alınan sonuçların referansla farkını yazıyor.

Olağan kapıdaki 43 vektörün tümü geçti. İki olumsuz koşumda da seri bitiş kaydı okundu. Birincisi `chacha/2.3.2`, ikincisi `poly1305/2.5.2-blok` için `BEKLENMEYEN` bildirdi. İkisinde de eksik `aead/2.8.2-coz` satırı ayrıca raporlandı.

İki QEMU konuğunda DHCP adres edinimi ve yenileme geçti. Ayrı Python istemcisi de sunucuyu doğruladı. Bu koşumda DHCP için ürün ya da beklenti değişikliği gerekmedi.

## 6. C157-008

[Dil tanımı](../../belgeler/dil/KEMGU_Dil_Tanimi_1.0.md) DT-TIP-002.06 uyarınca bağlamsız `-2147483648` geçerli. D-1390 (`c674c7959`) ile [çalıştırılan S13 satırı](../../test/dilkural129/sorular134.tsv) zaten kabul ve bu çıktıyı bekliyordu. [Soru kaydında](../../otomasyon/chatgpt/dalga134_sorular.md) kalan T001 gözlemi düzeltildi. 121 örneğin 22’si beklenen ret, kalan 99’u O0, O2 ve ASan ile geçti.

## 7. Sabit konum taraması

`calistir_yerlesim164` Python sözdizimi ağacında doğrudan `uygulama_hucre`, içe aktarma takma adları ve `hucre(c, …)` kısaltmalarındaki sayısal konum çiftlerini denetliyor. [Kalan konumlar](codex164_konumlar.tsv) dosya, çift, adet ve gerekçeyle sınırlı. Yeni sabitler ve kullanımdan düşmüş istisnalar hata. Yeni kapı `test_tumu` ve `kapi_sinifi_diger` bağımlılığıdır. QEMU açmaz.

Tablo dışındaki diğer çizim sözleşmeleri aşağıda. Statik denetim değişkenler üzerinden taşınan koordinatları veya özel piksel karşılaştırıcılarının tamamını çözmez. Kapsamı genişleyen yardımcı çağrılarının tümü QEMU’da çalıştırılmadı.

- Dalga 33, 36 ve 41’in duvarsız iki terminalli kareleri ile 42’nin çizim, sağlamlık ve döşeme senaryoları küçük çerçeve modelini ve eski oturum biçimini sınar.
- `dalga43_arm.py` ve `ramfb102.py` ayrı RAMFB çizimi ve kendi hücre okuyucusunu kullanır.
- Kenar, sürükleme, büyütme ve seçili alan deneylerinde hareketin hedefi ile sınır pikselleri test girdisidir. Görev çubuğu, masaüstü simgeleri ve kilit ekranı uygulama penceresinden bağımsızdır.

### C164-002 · Sürüklenen belge satır numaralarını kaybediyor

Ek havuzda `dalga42-surukle` önce Dosyalar penceresinin örttüğü durum satırında kaldı. Düzenle’yi görünen başlığından öne almak bu engeli giderdi. Ardından ilk dosya bırakıldığında düzenleyicinin sol kenarında `Birinci` göründü. Pencere (112, 96) konumundan 320 piksel sağa taşınmıştı. Modelde ilk metin hücresi 432 + 8 + 7 × 8 = 496 iken ilk glif x=440 konumundaydı. Yedi sütunluk fark satır numarası payının tamamı.

`test/kullanici/masaustu.kem` içinde normal açılış `b.numara` alanını iskeletli Düzenle için açıyor. `belge_birak_icerik` ise `belge_bos()` ile aldığı kapalı değeri değiştirmeden belgeyi atıyor. Aktif görünüm tercihini korumak için yalnız `build/d164/karsilastir/masaustu.kem` kopyasında yeni belge oluşturulduktan sonra `b.numara=t.belge.numara;` eklendi. Aynı kâhin bu kopyayla 80,74 saniyede rc 0 verdi. İçeriği açma, değişmiş belgeyi koruma ve kapanış onayı da geçti. Ürün dosyasına dokunulmadı. Tablodaki son sonuç asıl konukla alınan rc 2’dir. Beklenti kaydırılmadı.

## 8. Olumsuz denemeler

Ayrı süreçlerde yanlış istem konumu, üç alanlı pencere, eksik kurucu girdisi, sıfır ve iki alan eşleşmesi ayrı ayrı rc 1 verdi. Hata iletileri sırasıyla `modelle çelişen sabit konum`, `Pencere beş alan gerektirir`, `SeriKabuk kurucu argümanı`, `bulunan 0` ve `bulunan 2` içerdi.

Ürün ağacına yazmadan `test/kullanici/masaustu.kem` kopyasındaki tek `değişken x: tam32=p.x+8+sutun*hucre_gen;` satırında 8 yerine 9 kullanıldı. `DALGA42_KAYNAK` ve `DALGA43_KAYNAK` bu kopyayı gösterdi. Üç sınama da aynı derlenmiş kopyayı başlattı. İlk istemin (104, 128) konumundaki hücre karşılaştırması bozuldu. Üçü de `BeklemeAsimi` ve make rc 2 verdi.

| Hedef | Bozuk çizim süresi (sn) |
|---|---:|
| dalga42-pano | 151,87 |
| dalga47-esp-kopya | 80,40 |
| dalga48-duzenle | 72,87 |

## 9. Ölçüm tablosu

Süreler konak duvar saatidir. Önbellek ve ortak makine yükü değiştiğinden hız karşılaştırması yapılmadı. Önce sütununun kaynakları [158. dalga](codex158_genis.tsv), [160. dalga](codex160_bulgular.md) ve bu dalgadaki yerel çalıştırmalardır. Sonra sütunu yalnız bu dalgayı gösterir. Hedeflerde make, doğrudan komutlarda Python dönüş kodu kullanıldı.

| Hedef | Önceki ölçüm | Önce rc | Önce sn | Sonra rc | Sonra sn |
|---|---|---:|---:|---:|---:|
| `dalga42-erisim` | 164, taban | 2 | 134,39 | 0 | 34,6 |
| `dalga42-pano` | 158 | 2 | 66,691 | 0 | 27,13 |
| `dalga45-masa-yardim` | 158 | 2 | 81,646 | 0 | 77,54 |
| `dalga45-notlar-markdown` | 158 | 2 | 71,152 | 0 | 18,76 |
| `dalga45-arayuz` | 158 | 2 | 69,453 | 0 | 41,49 |
| `dalga45-doseme` | 158 | 2 | 69,902 | 0 | 58,56 |
| `dalga47-esp-kopya` | 158 | 2 | 68,993 | 0 | 43,27 |
| `dalga48-duzenle` | 158 | 2 | 70,635 | 0 | 16,76 |
| `dalga52-arama` | 158 | 2 | 62,654 | 0 | 51,66 |
| `dalga52-denetle` | 158 | 2 | 69,112 | 0 | 28,5 |
| `dalga52-baslangic` | 158 | 2 | 72,943 | 0 | 39,55 |
| `dalga52-son-dosyalar` | 158 | 2 | 63,426 | 0 | 24,02 |
| `dalga53-duzenle-ir` | 158 | 2 | 72,006 | 0 | 25,42 |
| `dalga42-uygulamalar` | 158 | 2 | 11,087 | 0 | 33,64 |
| `dalga42-ekran-goruntusu` | 164, taban | 1 | 11,06 | 0 | 72,11 |
| `dalga41-bosta (kısa)` | 164, taban | 1 | 41,42 | 0 | 69,2 |
| `calistir_kural_sabotaj` | 164, taban | 2 | 2,05 | 2 | 1393,86 |
| `calistir_dalga30_x86` | 158 | 2 | 32,598 | 0 | 82,7 |
| `calistir_dalga36_kripto` | 164, taban | 0 | 2,41 | 0 | 2,33 |
| `--sabotaj` | 164, taban | 1 | 0,56 | 1 | 1,7 |
| `--poly-sabotaj` | 164, taban | 1 | 0,72 | 1 | 1,36 |
| `dilkural134_ornekleri` | 164, taban | 0 | 117,73 | 0 | 195,4 |
| `dalga42-takvim` | 164, taban | 1 | 12,1 | 0 | 27,64 |
| `dalga42-dosyalar` | 158 | 0 | 21,078 | 0 | 20,93 |
| `dalga52-png-pano` | 164, taban | 1 | 70,2 | 0 | 28,97 |
| `dalga43-oturum` | 164, taban | 1 | 69,76 | 0 | 41,93 |
| `dalga42-surukle` | 164, taban | 1 | 63,32 | 2 | 71,83 |

Ekran görüntüsü, takvim, oturum, PNG pano, olağan vektörler ve sürükleme için taban betikleri geçici dizinden doğrudan çalıştırıldı. Bu satırların önce sütunu Python veya kabuk betiğinin, sonra sütunu make hedefinin dönüş kodudur. [160. dalgadaki](codex160_bulgular.md) ekran görüntüsü arızası 12 saniyede görülmüştü. Boşta oturum ve iki olumsuz vektör deneyi doğrudan Python ile koştu. Olağan vektör kapısı olumlu kontrol olarak eklendi. Olumsuz vektör deneylerinde rc 1 beklenir, ayırt edici kanıt hata nedeni ve seri bitiş kaydıdır.
