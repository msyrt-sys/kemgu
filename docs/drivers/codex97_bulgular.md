# Dalga 97 · Bulgular ve ölçüm sınırları

## Kullanıcı kılavuzu

- FAT32'de `yaz` yalnız yeni dosya oluşturur. İkinci yazma denemesinde
  `HATA var` ve ardından özgün içerik iki ayrı QEMU mimarisinde görüldü.
  `echo son > not.txt` satır sonuyla değiştirir. x86 imajına echo.elf
  eklenmezse yönlendirmede `HATA bilinmeyen komut` gelir.
- Kabukta tırnak içindeki `->` bile çıktı yönlendirmesiyle karışıyor.
  Bu yüzden ilk program düzenleyicide yazılıyor. ARM64 RAMFB deneme
  imajında /ram bulunamadı. Ortak alıştırmada FAT32 /ev kullanıldı.
- Kılavuzdaki her cümlenin QEMU karşılığı yok. Envanterde
  “ölçülmüyor” doğrudan kanıt bağlanmayan satırdır. Komut yardımının
  birebir eşleşmesi, seçeneğin kaynağa uygunluğu ve uygulamanın gerçekten
  çalışması ayrı denetimlerdir. Donanım ve fiziksel kurulum denenmedi.

## 1.0 sonrası

Bu koşumda ölçüt dışı bir özellik eklenmedi.

## Sistem belgeleri

- USB matrisi iki denetleyiciyle toplam 12 topoloji çalıştırıyor.
  Sayı ve benzersizlik aynı kapıda denetleniyor.
- `oku_satirlar` boş diziye sabitlenmiş değil. LF ve CRLF ile boş satır
  korunuyor, sonda satır ayracı fazladan satır üretmiyor. Yol hatalarını
  ve satırları geçici dosyalardan okuyan örnekle belge düzeltildi.
- ABI numaraları, imzalar, yazmaç sırası, dağıtıcı dalları ve adlandırılmış
  hata kodları kaynaklardan gelir. Serbest Türkçe girdi, dönüş ve hata
  açıklamalarını iki TSV sözlüğü tutar. Bu karşılaştırma bir işlevin
  her dönüş yolunun sözlükteki anlama uyduğunu ispatlamaz.
- Envanterin “ilgili deney” sütunu aynı konuya bakan kapıyı gösterir.
  Cümleyle bire bir ilişki yoksa “kapı” sütunu yine ölçülmüyor der.
  Standart kütüphanede her düz yazı satırını veya değişken girdili her
  parçayı çalıştıran genel bir yorumlayıcı yok.

## Sonuç tipi ve denetim kapsamı

`sonuc.md` içinde `E = metin` için yanlış LLVM çıktısı üretildiği
yazıyordu. Bu sınırlama eldeki derleyicide tekrarlanmadı. `tamam_yap`,
`hata_yap`, `harita`, `harita_hata`, `bagla` ve `opsiyonel_to_sonuc`
içeren örnekte hem başarı hem de metin hatası işlev sınırından taşındı.
Çıktı `42` ve `dosya yok` oldu. Bu örnekler bütün tip birleşimlerine
garanti vermez. Derleyicide doğrulanmış bir C97 kusuru çıkmadı.

07.43 durum dökümünden sonra `sonuc.md` için de çalıştırma denetimi
eklendi. “Güncel” yalnız ilgili sütundaki denetimi ifade eder. Donanım
yönergeleri için bu, yerel başvurularla sınırlıdır.

## Kanıt dökümü

Depo kökünde `python3 -B tools/belge/iddialar.py` komutunun son satırı
yeni `build/belge97-*` dizinini verir. `iddialar.tsv` belge, başlangıç
satırı, konu, tür, ifade, kapı ve ilgili deneyi içerir. `iletiler.tsv`
kaynak konumlarını, `cagri.tsv` ve `hata.tsv` ABI karşılaştırmasını,
`donusler.tsv` dönüş adaylarını, `durum.tsv` belge kapsamını kaydeder.

| KEMGU_OS belgesi | Satır | Kapıya bağlı | Ölçülmüyor |
|---|---:|---:|---:|
| Kullanici_Kilavuzu | 1588 | 592 | 996 |
| Program_Yazma | 202 | 146 | 56 |
| Syscall_ABI | 363 | 111 | 252 |
| Ag | 433 | 36 | 397 |
| Klavye_Duzeni | 226 | 77 | 149 |
| USB_Olaylari | 50 | 9 | 41 |
| Toplam | 2862 | 971 | 1891 |

Birimler davranış cümleleri, kod satırları, tablo girdileri ve bunlardaki
adlar, yollar ve tuşlardır. Örneğin aynı seçenek birkaç yerde geçebildiği
için 147 seçenek satırı 143 farklı komut ve seçenek çiftidir. Kapı bağı
kaynak, tablo veya konuk denetimi olabilir. Bu sayılar davranış kapsamı
yüzdesi vermez. Her komutun yardımı sınandı. Her komutun tüm davranışları
ve seçenek birleşimleri konukta çalıştırılmadı.

## Masaüstü başlığı

`dalga45-sanal-masa` ilk koşuda Alt+Sağ sonrasında terminal başlığını
eski konumunda bekledi. Pencere sürücüsündeki `pnc_adim` yatayda 8 piksel
ilerler. Ekran kaydı da başlığın x=72'den x=80'e gittiğini gösterdi.
Deney önce x=80 konumunu ve etkin masayı, ardından Alt+Sol ile x=72'ye
dönüşü kontrol ediyor. Dört masa, odak ve yeniden açılış denetimleri geçti.
