# Dalga 264 · Masaüstünde HTML kitaplık başvurusu

Linux düzeniyle eşleşen sayfa sayısı 8/66'dan 66/66'ya çıktı.
ARM64 QEMU'da 26/26 senaryo ve iki ekran kontrolü geçti.
5.000 kesme tamamlandı. Bunların 2.500'üne ayrıca bozuk baytlar eklendi.
Konakta 1 MiB açma süresi iki ek turda sayfa türüne göre %59,9–73,0 azaldı.
x86_64 masaüstü 4.056 bayt küçüldü. İmaj sınırına 20.832 bayt kaldı.

## Belgeyi açma

`belgeler/kitaplik/` içindeki HTML dosyalarını aynı dizinde tut.
KEMGU-OS'ta Dosyalar'dan `index.html` açılınca metin tarayıcısı gelir.
Tarayıcıda Ctrl+L ile de tam yol girilebilir. QEMU deneyi dosyaları
`/ev/is/` altında tutar. Örneğin `/ev/is/fft.html#ornek-1` ilk programa gider.
Dosyalar yalnız deneme imajına yerleştirildi. Üretim imajına gömülmedi.

| İş | Tuş |
|---|---|
| Bağlantı seç, aç veya odağı kaldır | Tab, Shift+Tab, Enter, Esc |
| Metni bul, sonraki eşleşmeye git | Ctrl+F, Enter, F3 |
| Satır, sayfa ve iki uç arasında gez | Yukarı ve aşağı ok, PgUp ve PgDn, Home ve End |
| Geçmişteki konuma dön veya ilerle | Alt+Sol, Alt+Sağ |

Yerel belgede fare ve klavye aynı bağlantı çözümünü kullanır.
Çapa veya aynı dizindeki başka bir HTML dosyası açılır. Üst dizine,
kaynak dosyalara ve dış adreslere geçilmez. Yerel adresler kalıcı
HTTP geçmişine yazılmaz. Son 16 konum pencere açıkken saklanır.

## Düzen ve etkileşim

[Linux tablosu](../../tests/html264/duzen.tsv) 46 kitaplık ve 20 el yapımı
sayfayı kapsar. Python HTMLParser bağımsız olarak 174.983 harf, 3.293
bağlantı ve 613 çapa üretti. 31 sütunda 8.503, 79 sütunda 5.550 satır
var. Kapı hem tabloyu yeniden hesaplar hem KEMGU çıktısını harf, biçim,
bağlantı numarası, hedef, çapa ve satır uçları düzeyinde karşılaştırır.
Eski metin yolunda çapa dökümü yoktu. 58 farkın tümü görünür metin
kaybı anlamına gelmez.

Başlıklar altı düzeyi taşır. H3–H6 aynı renkte çizilir.
Listeler numara veya madde imi, tablolar satır ve hücre ayracı kullanır.
Ön biçimli kodda satır sonları ve girintiler korunur. Bir sekme dört
boşluktur. Stil ve betik içeriği çalıştırılmaz. Bu görünümde CSS,
hücre birleştirme veya betikli kitaplık araması yoktur.

ARM64 TCG senaryoları olay bekleme noktasında geçici masaüstü ELF'ine
girdi verir. Yeni FAT imajında bütün kitaplık var. Dizin ve FFT sayfası
ile iki el sayfası açılır. Dizindeki 516. bağlantıya geri sarma, eksik
hedef, 65.537 bayt ret, geri dönüşten sonra yeni dal ve başa dönüş
denetlenir. Başlık ile eksik hedef uyarısının pikselleri PSF yazı tipi
kullanılarak RAMFB'den ayrıca doğrulanır.

## Bir MiB maliyeti

ARM64 Linux'ta 19 numaralı işlemciye sabitlenmiş üç ikili,
11'er tekrar. Sıra her yinelemede ters çevrildi. Tabloda en
küçük süreler var. Üç açma işi satır oluşturma ve tek görünüm
okumadan daha pahalıydı. Her iki tur bu üç işi kapsadı.

| İçerik | İlk ms | İkinci ms | Üçüncü ms | Azalma | Son turda bir görünüm µs |
|---|---:|---:|---:|---:|---:|
| Yazı | 37,132 | 16,950 | 10,038 | %73,0 | 0,625 |
| Kod | 37,540 | 21,206 | 14,924 | %60,2 | 0,473 |
| Dizin | 35,252 | 20,861 | 14,136 | %59,9 | 0,355 |

İlk sürüm ecf9a3743. İkinci sürüm a7424a50e, karakter başvurularını
tüketilmiş aralıkta çözüyor. Üçüncü sürüm bf9bc6d17, çözülmüş
kod noktalarını doğrudan okuyor. %3 altı fark kazanç sayılmadı.
Yük değiştiği için farklı zamanlarda yapılan tekil ölçümler
[ilerleme notunda](../../otomasyon/chatgpt/codex264_ilerleme.md) ayrı tutuldu.

Açma, bellekteki baytlardan 67 sütunluk satır tablosuna kadar sürer.
Kaydırma, ilk ve son konum dahil 128 konumda 16 satırlık harf kodlarını
okur. Toplamı bağımsız Python hesabına eşit olmalıdır. Dosya G/Ç,
klavye, renk ve piksel çizimi bu sürelerin dışındadır. Masaüstündeki
64 KiB sınırı ve grafik okuyucunun ayrı bütçeleri korunur. 1 MiB
deneyi yalnız konaktadır.

## Dayanıklılık ve sınırlar

264 tohumuyla her örnekte rastgele bir bayt konumunda kesim yapıldı.
Tek numaralı örneklere ayrıca 1–16 rastgele bayt eklendi. Yüzlük
partilerde on sabit tanık, üç saniyelik süreç sınırı, satır ilerlemesi,
tam kapsama, skalerler, bağlantı indisleri ve çapa sırası denetlendi.
5.000 örnekte 6.072.209 harf işlendi. Bu bir sonlanma ispatı değildir.

- [C264-001](codex264_yamalar/C264-001.md) yoğun belgede erken kesilmeyi giderir.
- [C264-002](codex264_yamalar/C264-002.md) gizli öğeden sonraki yazıyı korur.
- [C264-003](codex264_yamalar/C264-003.md) eksik hedef uyarısını ilk karede gösterir.
- [C264-004](codex264_yamalar/C264-004.md) ek Dalga 166 denetimindeki
  iki kısayol sayısı uyuşmazlığını gösterir. Görev tabanında da
  kırmızı. Denetleyici kapsam dışında kaldı.
- [C264-005](codex264_yamalar/C264-005.md) satır çiziminde tek
  başvuruyla altı uygulamanın açılışını %11,7–15,1 daha az komutla
  tamamlar. Dalga 248 artık özgün eşiklerle geçiyor.

Derleyici kusuru gözlenmedi. Üretim ELF'i ARM64'te 1.369.160 →
1.369.328, x86_64'te 1.556.088 → 1.552.032 bayt. Büyüme tavanı
10.000, PC imaj sınırı 1.572.864 bayt. Yeni gezinme senaryoları
ARM64'te koştu. Fiziksel aygıt ve dış ağ kullanılmadı.

## Tekrar

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_html264
/home/msyrt/sinirli.sh python3 -B tests/html264/hiz.py
KEMGU_HIZLANDIRICI=tcg /home/msyrt/sinirli.sh python3 -B tests/html264/boz.py
```

Kapı hazırlanmış çekirdek üzerinde 60 saniye ile sınırlı.
Son çizim değişikliğinden sonra masaüstü ELF derlemesi dahil
34 saniyede geçti. `boz.py` ayrıca eksik kesme sonuçlarını, son
görünümün atlanmasını, yedi ayrı düzen hatasını ve aynı geçici
ELF içinde altı gezinme hatasını sınar.
Kâhin tablosu yalnız bilinçli örnek değişikliğinde
`python3 -B tests/html264/duzen.py --yaz` ile yenilenir.
