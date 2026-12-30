# Dalga 261 · Masaüstünde günlük kullanım

İlk 45 senaryodan 41'i geçti. Son koşumda 48 senaryonun tamamı geçti.
Terminalde Shift+Home ve Shift+End, pencerelerde Alt+Shift+Tab çalışıyor.
İzleyicide PID kopyalama artık hata kutusu açmıyor.
Saat dilimi, klavye ve tema ikinci ARM64 açılışında korundu.
48 işte komut sayısı %23,29 düştü. PC üretim ELF'i 4.176 bayt büyüdü.

## Önce ve sonra

Taban `h0/k120` (808494326), görev a5dd63cd9. İlk koşumda tek çocuk
süreç vardı. İzleyici sınaması sonra bütün yuvaları doldurdu. İki sarma
ve küçültme düğmesine geçiş eklendi. Başlangıçtaki dört ret üç
uygulama davranışından kaynaklandı. Derleyici kusuru gözlenmedi.

| Alan | Sayı | Gözlem |
|---|---:|---|
| Terminal | 14 | `çığ taş` içinde geriye seçme, kopyalama, sona yapıştırma, geri alma ve seçili metni değiştirme geçti. [Satır uçları](codex261_yamalar/C261-002.md) seçim çapasını koruyor. 98 → 97 → 98 sütunda metin korundu. 100 satır çıktıdan sonra PgUp üst sınırda durdu, PgDn bir sayfa indi, yazma canlı satıra döndü. |
| Ayarlar | 8 | +14:01 reddedildi. Esc ilk +03:00 değerini korudu. −03:30, US ve Açık hem pencereyi hem makineyi yeniden açınca korundu. FAT'ta ortak klavye tr-q kaldı. Özel kaydın iki baytı 3 ve 1. Kalıcılık için ürün değişikliği gerekmedi. |
| İzleyici | 9 | Sekiz yuvanın sonundaki [PID kopyalandı](codex261_yamalar/C261-001.md). Delete onay istedi. Home hedefi değiştirmedi. Esc iptal etti. Yeniden Delete ve Enter sonrasında seçilen çocuğun çıkış kodu 143, kalan süreç sayısı 7. Masaüstünün kendi PID'sini sonlandırma isteği reddedildi. |
| Görüntüleyici | 7 | 1.000 PNG ve bir metin dosyası arasından yalnız resimler listelendi. Yakınlaştırma, End ve son öğede sağ ok geçti. 12 bayta kesilmiş r998.png hata kutusu açtı. Esc ve sağ ok ile r999.png açıldı. Home başa döndü. |
| Pencere | 10 | [Ters geçiş](codex261_yamalar/C261-003.md), her iki yönde sarma, Tab ve Enter ile küçültme, Alt+Tab ile geri getirme geçti. Başlık sol üst ve sağ alt uçlara sürüklenince pencere çalışma alanının içinde kaldı. |

## Ek turlar

İlk ölçümde bütün işler tamamlanıyordu. Üç koşum da aynı 48 işi
uyguladı. Her yeni turda önceki turun komut sayısı en yüksek üç işi
seçildi. ARM64 TCG, tek vCPU, 1280 × 800 ve Dalga 207 eklentisi.
Sayaç iki saat okuması arasında kullanıcı ELF adres aralığını ölçer.
Girdi dizisindeki açma, kapama ve çizim de işin maliyetine dahildir.
Üç turda toplamlar 543.810.023 → 451.047.255 → 416.498.838.
Son kâhinle (523a22da2) tekrar 417.138.312 komut ölçüldü. Özetteki
%23,29 bu tekrarla ilk ölçüm arasındaki düşüştür.

| Tur | İş | Önce | Sonra | Azalma |
|---|---|---:|---:|---:|
| 2 | Negatif saat farkı | 39.093.695 | 14.546.930 | %62,79 |
| 2 | Geçersiz saat farkı | 34.702.794 | 10.153.580 | %70,74 |
| 2 | Tema seçimi ve uygulama | 29.254.337 | 19.189.774 | %34,40 |
| 3 | Geçmişin başına kaydırma | 25.008.553 | 11.252.859 | %55,00 |
| 3 | Sağ alta sürükleme | 24.031.287 | 22.393.674 | %6,81 |
| 3 | Ters yönde başa sarma | 22.305.857 | 15.150.729 | %32,08 |

İkinci turda düzenleme alanı açık kaldığında araç çubuğu tazeleniyor.
Oklarla ayar seçerken liste kaymıyorsa eski ve yeni satırlar çiziliyor.
Tema değişince bütün ekran güncelleniyor. Üçüncü turda boş hücrelerin
taranması kısaltıldı. Seçim, komut istemi ve farklı renkteki zeminler
korundu. Üst sınıra dayanan PgUp aynı geçmişi tekrar çizmiyor.

Üçüncü turun ilk denemesinde canlı satırlar da geçmiş üzerinden okundu.
Sağ alta sürükleme 25.853.322 komuta yükseldi. Bu değişiklik atıldı.
Son sürümde canlı satırlar kendi hücre dizilerinden okunuyor. Tema işi
ikinci turdan üçüncüye 19.189.774 → 19.758.837 oldu. %3 altındaki
farklar kazanım sayılmadı.

Üretim ELF boyutları ARM64 için 1.360.824 → 1.365.064,
x86_64 için 1.547.816 → 1.551.992 bayt. PC'de büyüme sınırı
15.000 bayt, imaj sınırına kalan pay 20.872 bayt.

## Tekrar ve sınırlar

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_masa261
KEMGU_HIZLANDIRICI=tcg /home/msyrt/sinirli.sh python3 -B tests/masa261/masa.py --olc
KEMGU_HIZLANDIRICI=tcg /home/msyrt/sinirli.sh python3 -B tests/masa261/boz.py
```

Geçici test ELF'i olay bekleme noktasından klavye ve fare girdileri
verir. Uygulama açılışları Dalga 135 yolunu kullanır. Zamanlayıcıya
bağlı yenilemeler kapalıdır. Her koşumda yeni FAT imajı oluşturulur
ve aynı imaj ikinci QEMU'da açılır. PSF, ayar seçiminin ve yazılan
saat farkının piksellerini denetler. On RAMFB karesinin her biri
iz tamponu ve satır kısaltma kapalıyken yeniden çizilir. Ölçüm kipinde
kare beklemeleri yoktur.

Yeni senaryolar ARM64'te koştu. x86_64 için mevcut regresyonlar
kullanıldı. Fiziksel klavye, çoklu monitör, eşzamanlı ayar yazımı
ve 1.024 girdiyi aşan dizinler sınanmadı. [İlerleme kaydı](../../otomasyon/chatgpt/codex261_ilerleme.md)
kapıları, süreleri ve bozma sonuçlarını içerir.
