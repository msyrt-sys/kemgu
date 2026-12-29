Altı uygulama ekran boyuna uyan ortak bir pencere düzenine geçti ve çizim altı yolda daraltıldı.
1280×800'de Terminal 32×8 yerine 98×28 hücreyle açılıyor, tek tuşta sunulan piksel sayısı %97,1 azaldı ve yüzüncü turda iş artmadı.
Uygulama başına elle seçilen yer aynı oturumda hatırlanıyor, bütünleştirme takımını Claude çalıştıracak.

# H6 • Yerleşim ve çizim

## İlk açılış

[Önce](codex135_ekran/once.tsv) ve [sonra](codex135_ekran/sonra.tsv) listelerinde
her satır bir GOP görüntüsüne karşılık gelir. Kip, sahne ve dönemden
dosya adı elde edilir. Örnek olarak Dosyalar [önce](codex135_ekran/once_1280x800_dosyalar.png)
ve [sonra](codex135_ekran/sonra_1280x800_dosyalar.png) açıldığında en alttaki
F7 Çöp kısayolunu karşılaştırabilirsiniz.

| Fiziksel ekran | Arayüz | İlk pencere, fiziksel piksel | Terminal | En düşük ölçülen oran |
| --- | ---: | ---: | ---: | ---: |
| 1024×768 | %100 | 672×520 | 82×27 | 5,54 |
| 1280×800 | %100 | 800×536 | 98×28 | 5,54 |
| 1366×768 | %100 | 848×520 | 104×27 | 5,54 |
| 1920×1080 | %200 | 1344×944 | 82×24 | 5,54 |

- Odak rengi normal temada 4,42'den 5,54'e çıktı. PSF kalıpları görüntüdeki
  simgeler, başlıklar, araç ve durum satırları, içerikten beklenen metinler
  ve görev çubuğu göstergeleriyle karşılaştırılır. Oran, eşleşen hücrelerin
  doğrusal sRGB parlaklıklarından hesaplanır. Fotoğrafın renkleri metin
  kontrastına katılmaz. Bu ölçüm varsayılan temadaki dokuz sahneyi kapsar.
- Geometri listesi mantıksal pikseldir. Başlığın üst boşluğu ilk eşleşen
  rasterden, içerik payları pencere ve hücre ölçülerinden denetlenir.
  Başlangıçta 36 sahnenin 33'ünde bulgu vardı. Dört ekranın her birinde
  20 bozulma ayrı ayrı denenir. Kontrast sabotajı harf maskesini korur.
- Kabuk sözcüğü boşluktan sarar. Satırdan uzun tek parça veride ve
  ham VT çıktısında hücre akışı korunur. Düzenle dosyaya yeni satır
  eklemez, yatay görünümün sağında kalan metni … ile bildirir.
  Dosyalar'da F1, seçilen ad için ayrı satırlar açar.
- Yeni açılış konumu elle verilmiş konum sayılmaz. Aynı uygulamanın ikinci
  örneği, tam ekran ve kenara döşeme normal boy tercihini değiştirmez.
  Açık pencerelerin var olan oturum dosyası ayrı çalışır.

## Olay başına çizim

`olc_masa135` iki geçici ELF derler. Karşılaştırma sürümünde yalnız
çizim kararları B sonundaki yollara döner. Her ikisinde de aynı saat ve
yük örneği kullanılır, açılış animasyonu kapatılır. ARM64 RAMFB üzerinde
her adımın 1280×800×3 baytı karşılaştırılır. Canlı giriş ve çıkışlar
ayrıca 117 ve 127'de sınanır.

Piksel, sunuma verilen satır veya dikdörtgen alanıdır. Hücre çağrıları
karakter başına 8×16 piksel ekler. Aynı yer iki kez sunulursa iki kez
sayılır. Glif, taramanın ilk satırına giren boşluk dışı karakterdir.
Yeniden çizilen alan da toplama girer. Ölçüm kodu
yalnız geçici test kopyasındadır.

Piksele göre en pahalı beş olay Dosyalar açma, belge açma, çapraz
sürükleme, Dosyalar kapatma ve belge kapatmadır. İki kapatma eşit
maliyettedir. Açılışlar pencereyi ve yeniden boyutlandırılmış içeriği
ayrı ayrı çizer. Aşağıdaki tablo açma ve kapatma maliyetini de içerir.

| Olay | Önce piksel | Sonra piksel | Önce glif | Sonra glif |
| --- | ---: | ---: | ---: | ---: |
| dosya aç | 1260544 | 1260544 | 300 | 300 |
| belge aç | 1260416 | 1260416 | 700 | 700 |
| sürükle | 985072 | 857600 | 82 | 124 |
| dosya kapat | 830720 | 830720 | 108 | 108 |
| kapat | 830720 | 830720 | 108 | 108 |
| köşeye | 531632 | 531632 | 67 | 67 |
| terminal | 428800 | 12544 | 67 | 2 |
| imleç | 428800 | 12544 | 67 | 2 |
| dosya seç | 428800 | 11264 | 116 | 7 |
| belge imleci | 428800 | 256 | 474 | 2 |
| yaz | 428800 | 4352 | 476 | 30 |
| kaydet | 428800 | 2048 | 471 | 10 |
| tut | 36545 | 36545 | 41 | 41 |
| menü aç | 27648 | 27648 | 119 | 119 |
| menü seç | 27648 | 4608 | 119 | 16 |
| menü kapat | 27648 | 27648 | 5 | 5 |
| bildirim | 7936 | 7936 | 24 | 24 |
| bildirim sonu | 7936 | 7936 | 0 | 0 |
| kaydır | 7168 | 4096 | 56 | 32 |
| saat | 1024 | 128 | 8 | 1 |
| başlangıç | 0 | 0 | 0 | 0 |
| bırak | 0 | 0 | 0 | 0 |

Terminal yalnız giriş satırını, menü eski ve yeni seçimi, saat değişen
saniye basamaklarını sunar. Dosyalar ve Düzenle önceki ızgarayla
karşılaştırılan hücre aralıklarını yeniler. Hasar bölgeleri yalnız
birleşik alan daha pahalı değilse birleştirilir. Çapraz taşımada iki
köşeyi atlamak 127.472 piksel kazandırdı. İki alanın kesişiminde
harfler yeniden tarandığı için 42 ek glif çizildi.

100 tur aynı oturumda tek baytlık belgeyi açar, karakteri siler, dönüşümlü
a ve b yazar, Ctrl+S ile kaydeder ve Alt+F4 ile kapatır. Her turda
kirli durumundan kayıtlı durumuna geçiş, sonunda gerçek FAT ve son bayt
denetlenir. İlk ve son tur 2.095.616 piksel ve 311 glif, değişim %0.
Bu deney çizim miktarını ölçer, saatler süren bellek profili çıkarmaz.

## C135-001 • Sabit adlı desen

Bu ağaçta ad deseni ilk kola bağlanıyor. Tür adlarını karşılaştıran
araç satırlarında açık eşitlik kullandım. Aynı davranış iki araçta da
görüldüğünden bunu derleyiciler arası fark olarak sınıflandırmadım.
Derleyiciye müdahale edilmedi.

```kem
sabit BIR: tam32=1;
sabit IKI: tam32=2;
işlev sec(n: tam32) -> tam32 {
    eşleş n {
        BIR=>{ ver 1; }
        IKI=>{ ver 2; }
        _=>{ ver 0; }
    }
}
işlev main() -> tam32 { ver sec(2); }
```

Örneği `build/sabit135.kem` olarak kaydedip depo kökünde çalıştırın.

```bash
for d in kurucu codegen
do
    build/$d --llvm build/sabit135.kem >build/$d-135.ll
    clang -x ir build/$d-135.ll -x none build/kdl_runtime.o build/kdl_runtime_mmio.o -o build/$d-135
    build/$d-135
    echo "$d rc=$?"
done
```

Ölçülen çıkışlar `kurucu rc=1` ve `codegen rc=1`. Değer karşılaştırması
olsaydı dönüş 2 olurdu. Bu depoda `build/kemgu` ve `build/codegen`
bayt bayt aynı. C bootstrap karşılaştırması yapılmadı.

## 1.0 sonrası

Kesintisiz grafik oturumunda farklı temaları ve çözünürlük değişimlerini
birlikte içeren uzun süreli görsel ölçüm bu H6 deneyinin dışında kaldı.
