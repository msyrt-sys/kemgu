# Dalga 270 · Ekran ölçekleri ve çözünürlükler

20 uygulama, beş çözünürlük ve dört ölçekle iki mimaride de 400/400 geçti.
1024×768 ve %200'de Dosyalar'ın on işlemine de fareyle erişiliyor.
F10 artık oturumluk %125'i de seçiyor. İmleç ölçek değişiminde yerini koruyor.
2560×1440'ta ölçekli tam kare başına komut sayısı %72,98 ile %83,12 arasında azaldı.
x86_64 üretim ELF'i 1.556.168 bayt kaldı. Dört GOP karesinin RGB özetleri değişmedi.

## 1. Yerleşim matrisi

Taban `0cb08bb52`, görev `4020bd864`. Çözünürlükler 1024×768,
1280×800, 1366×768, 1920×1080 ve 2560×1440. Her birinde %100,
%125, %150 ve %200 denendi. Menüdeki kapatma, yeniden başlatma ve
uyku komutları çıkarılınca 20 pencere türü kalıyor.

| Uygulamalar | Her düzende ölçülenler |
|---|---|
| Terminal, Dosyalar, Düzenle, Görüntüleyici, Ayarlar, Görev yöneticisi | Başlık, pencere sınırları, hücre alanı, iki pencere denetimi ve toplam 27 araç |
| Takvim, Hesap makinesi, Metin tarayıcı, Resim galerisi, Dosya arama, Sistem Bilgisi, Saat, Müzik, Masaüstü Yardım, Günlükler, Arşiv yöneticisi, Güncelleme geçmişi, LLVM IR, Okuyucu | Başlık, pencere sınırları, hücre alanı ve iki pencere denetimi |

ARM64 RAMFB 1280×800. Hızlı kapı, geçici ELF'te ekran boyutunu
okuyan satırların yerine matris ölçülerini veriyor. Her uygulama
gerçek açılış ve VT boyutlandırma yolundan geçiyor. Başlık ve araç
satırları konukta ayrı bir satıra çizilen etiketle karşılaştırılıyor.
Araçların ilk fiziksel pikselinde basılıp son pikselinde bırakılıyor.
Üretilen klavye kodu doğrulanıyor. Eylem çalıştırılmıyor.

Ek x86_64 deneyinde beş ayrı QEMU açılışı yapıldı. Donanımın bildirdiği
GOP eni, yüksekliği, satır adımı ve biçimi denetlendi. Her uygulama
tam ekrana çizildi. QMP ile okunan şeritte 400 başlık ve 540 araç
etiketinin ön plan pikselleri bağımsız PSF rasteriyle eşleşti. Bu
yol 1366 sütunun tamamını GOP belleğinden okuyor.

## 2. Dosyalar

İlk matris 399/400 geçti. [C270-001](codex270_yamalar/C270-001.md)
için 512 mantıksal pikselde Kopya, Taşı ve Çöp düğmeleri
oluşturulmuyordu. Başlığın boş alanına yerleştirilince üçü de
çizildi ve doğru tuş kodunu verdi. Diğer 399 açılış geçti.

## 3. Açık pencereler ve işaretçi

Ayarlar'da F10 sırası %100 → %150 → %200 → %125 → %100.
[C270-002](codex270_yamalar/C270-002.md) için %125'te her dört
kaynak sütunu artık beş fiziksel sütuna açılıyor. Ortak ayar
çözücüsü %125'i kabul etmiyor. Bu seçim oturumla sınırlı.
Saat ayarını +03:00 olarak kaydettiğimde bellekte %125,
diskten geri okunan ayarda %200 ve 180 dakika vardı.

[C270-003](codex270_yamalar/C270-003.md) için fareyi (399, 235)
noktasında bıraktım. İlk ölçümde %150 ve %200'de beyaz artı o
pikselden ayrıldı. Son fiziksel konum saklanınca beş karede de
aynı pikselde kaldı. Solda döşeli terminal çalışma alanının yarısını
kapladı. Ayarlar odakta ve sınırlar içinde kaldı. İki pencerenin
sütun sayısı da yeni genişliğe uydu.

## 4. Büyük ekranda maliyet ve iki ek tur

x86_64 TCG, tek vCPU, 2560×1440. Dalga 207 sayacı iki zaman okuması
arasındaki kullanıcı ELF komutlarını saydı. İz kapalıyken arka plan,
terminal ve görev çubuğu yeniden çizildi. Saat sabitlendi.
Çekirdek zamanı, QMP beklemesi ve fiziksel aygıt gecikmesi ölçüme
dahil değil. Başlangıç sütunu doğru %125 veren `692ec92f1`.
Eski %125 yolu farklı pikseller ürettiğinden kıyas dışı.

| Ölçek | İlk doğru kare | 2. tur | 3. tur | Toplam azalma |
|---|---:|---:|---:|---:|
| %100 | 9.730.846 | 9.730.846 | 9.730.846 | — |
| %125 | 91.444.935 | 17.755.004 | 15.437.912 | %83,12 |
| %150 | 72.540.121 | 44.352.230 | 18.015.993 | %75,16 |
| %200 | 49.488.744 | 17.715.558 | 13.372.097 | %72,98 |

İkinci turda en pahalı üç ölçek için hizalı piksel çiftleri tek
sözcükte taşındı. Üçüncü turda aynı üç ölçekte tam küme sayısı
döngüden önce hesaplandı. %150'de 1707 sütunluk kaynağın her ikinci
satırı dört bayt kayıyordu. İlk pikselin iki kopyasını ayırınca
kalan çiftler hizalandı. Üçüncü turun ek kazançları sırasıyla
%13,05, %59,38 ve %24,52. İlk doğru sürümün dört tam ekran RGB
özeti iki turda da korundu. %3 altı değişimler kazanç sayılmadı.

## 5. Okunurluk

Beş gerçek RAMFB karesinde Ayarlar başlığı ile Yazı ve Tema
satırlarının 8×16 hücreleri PSF ile eşleşti. İki satır tabanı
arasındaki 24 mantıksal piksel dört ölçekte 24, 30, 36 ve 48
fiziksel piksele karşılık geliyor. Dört yatay başlangıç evresi,
tek satır adımı, 32 satırlık şerit geçişi ve alt kenarda kırpma
renk deseninin ters dönüşümüyle kontrol edildi. İlave yazı tipi
veya aralık değişikliği gerekmedi.

## 6. Tekrar ve sınırlar

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_olcek270
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_x86_masa100
export KEMGU_HIZLANDIRICI=tcg KEMGU_ELF_ONBELLEK=1
/home/msyrt/sinirli.sh python3 -B tests/olcek270/boz.py
/home/msyrt/sinirli.sh python3 -B tests/olcek270/gop.py
/home/msyrt/sinirli.sh python3 -B tests/olcek270/maliyet.py
/home/msyrt/sinirli.sh python3 -B tests/masa231/boyut.py
```

Kapı ARM eşlik zincirinde, süre sınırı 60 saniye. Uzun GOP
matrisi ve komut sayımı ayrı çağrılıyor. ARM64 üretim ELF'i
1.369.392 → 1.365.296, x86_64 1.556.168 → 1.556.168 bayt.
PC'de 8.000 baytlık ek bütçe kullanılmadı. Derleyici kusuru gözlenmedi.

Kontrol açılış yerleşimini kapsıyor. Her belgenin içeriği, her
iletişim kutusu, elle aşırı daraltılan pencereler, çoklu monitör
ve fiziksel donanım sınanmadı. Ortak ayar biçimi kapsam dışı.
[İlerleme](../../otomasyon/chatgpt/codex270_ilerleme.md) kapıların
sürelerini ve bozma sonuçlarını içerir.
