# Dalga 254 · Düzenle ve Dosyalar

ARM64 QEMU'da ilk 31 senaryonun 26'sı geçiyordu. Son sürümde 42/42 geçti.
Türkçe F düzeninde ğ tuşuyla istemeden silme düzeltildi.
Dosyalar bitişik aralıkları kopyalıyor, taşıyor ve onayla siliyor.
42 işte toplam kullanıcı komutu 905.698.373'ten 473.136.961'e indi.
PC üretim ELF'i 1.547.816 bayt. 1.572.864 baytlık sınıra 25.048 bayt kaldı.

## Önce ve sonra

Taban `h0/k120` (973a9b0c1), görev 642fa0b62. İlk denemeden sonra
ölçümdeki UTF-8 uzunluğu ve FAT adları düzeltildi. Sonuçlar düzeltilmiş
kâhine ait. Bir bölümün sonunda yapılan işlemler sonraki bölümün girdisi
olabilir. Kapanışta dosya içerikleri konuk dışında ayrıca okunur.

| İş | Taban | Son sürüm |
|---|---|---|
| Geri alma | Ctrl+Z ve Ctrl+Y çalıştı. Ctrl+Shift+Z sonuç vermedi. | İki yineleme kısayolu aynı geçmişi kullanıyor. |
| Bul | Ctrl+F çalıştı. F3 ilerlemedi. | F3 son aramayı yineliyor, sona gelince başa sarıyor. İlk kullanımda arama alanını açıyor. |
| Değiştir | Ctrl+H, metin, karşılık, 1 veya 2 | Tek eşleşme ve tümü sınandı. İki değişiklik tek Ctrl+Z ile geri alındı. |
| Gezin | Ctrl+G ile geçerli ve geçersiz satır sınandı. Ctrl+Sol bir karakter ilerledi. | Ctrl+Sol/Sağ sözcük sınırına gidiyor. Shift eklenirse seçim yapıyor. |
| Büyük dosya | 8.192 satır açıldı. | Önizleme sonrası tam boy, 8.192. satırın bayt konumu, aşağı kayma ve geri alma korundu. |
| Kapat | Kirli belgede Alt+F4 uyardı. | Esc ve Türkçe F'de H ile dönülebiliyor. Kaydet, geri al, yinele sonunda uyarısız kapanıyor. |
| Tek dosya | F6 aynı klasörde yeni ad veya farklı hedef yolu alıyor. | Var olan hedef korunuyor. Dosya seçmeden F6 hata kutusu açıyor. |
| Çoklu seçim | Shift+Ok yalnız etkin satırı değiştirdi. | Shift+Yukarı/Aşağı, Home/End ve PgUp/PgDn aralığı uzatır. Ctrl+A tüm listeyi seçer. Esc aralığı bırakır. |
| Toplu işlem | F6 yalnız bir öğeyi işledi. | F5 kopyalar, F6 taşır. Mevcut hedef klasörünü yazın. İkinci addaki çakışma ilk yazımdan önce durdurur. |
| Silme | Türkçe F'de fiziksel E konumu olan ğ, silmeyi onayladı. | Delete seçim sayısını gösterir. E onaylar, H vazgeçer. Kurulu diskte F7 ile çöp, F8 ile geri alma sınandı. |
| Klavye | Türkçe Q girişinin uygulama yolu çalıştı. | Virtio klavyeden `şİğüöçıĞÜÖÇŞ` yazılıp kaydedildi. FAT'taki 24 bayt eşit. [C254-001](codex254_yamalar/C254-001.md) F düzenindeki yanıtları kapsıyor. |

## Komut sayısı

İlk ölçüm işlevler eklendikten sonraki afc8d4eb3 sürümüne ait. Eksik
işlemi daha hızlı saymamak için her üç sürümde aynı 42 işi tamamladım.
İkinci turda Dosyalar, üçüncüde Düzenle için açık kalan metin
isteminde yalnız araç çubuğu çiziliyor. İstem açılırken, kapanırken veya
pencere çok alçakken önceki tam çizim yolu korunuyor. Her turda bir
önceki ölçümün en pahalı üç işi seçildi.

| Tur | İş | Önce | Sonra | Azalma |
|---|---|---:|---:|---:|
| 2 | Tek taşıma | 113.537.408 | 22.752.609 | %79,96 |
| 2 | Aralık taşıma | 76.898.009 | 30.498.688 | %60,34 |
| 2 | Ad değiştirme | 62.022.001 | 21.582.179 | %65,20 |
| 3 | Tümünü değiştir | 47.628.023 | 14.514.361 | %69,53 |
| 3 | Tek değiştir | 47.535.186 | 14.421.524 | %69,66 |
| 3 | Son dolu satıra git | 33.396.979 | 14.037.326 | %57,97 |

ARM64 TCG, tek vCPU, 1280 × 800. Dalga 207 eklentisi, iki saat
işareti arasında yalnız masaüstü ELF'inin çalıştırdığı komutları sayar.
Bir iş tuş dizisiyle birlikte pencere açma ve kapama da içerebilir.
Üretim ELF'leri ARM64'te 1.352.496 → 1.360.824 (+8.328),
x86_64'te 1.547.744 → 1.547.816 (+72) bayt.
Üç turda toplamlar 905.698.373 → 592.420.015 → 473.134.924.
Dalga 100'ün klasör oluşturma ve çakışma denetimleriyle uyum için
tek ve çoklu dosya yazımını yeniden ortaklaştırdım. Son kaynak
31f0a5a58 ile 42/42 ve 473.136.961 komut ölçtüm. İlk tura göre
azalma %47,76. Son iki ölçüm arasındaki fark %3'ün altında.
Duvar süresi ve fiziksel donanım hakkında çıkarım yapılmadı.

## Tekrar

```sh
make -j1 -f Makefile -f tests/drivers/Makefile.drivers calistir_masa254
/home/msyrt/sinirli.sh python3 -B tests/masa254/boz.py
KEMGU_HIZLANDIRICI=tcg /home/msyrt/sinirli.sh python3 -B tests/masa254/gunluk.py --olc
```

İlk komut kurulu sistemi içeren FAT imajını `build/` altında geçici dizinde
oluşturur. Test ELF'i üretim kaynağından hazırlanır. Uygulama açma
işlemleri Dalga 135 yolunu kullanır. Tuşlar normal olay dağıtımına
girer. Türkçe Q dizisi QMP üzerinden, diğerleri hazır olay olarak
verilir. Arka plan zamanlayıcısı kapalıdır. Normal koşumda dört
istemin ve iki seçili adın pikselleri PSF ile karşılaştırılır.
Ölçümde kare beklemeleri kapalıdır. Senaryo sırası ve sayısı, uygulama
durumu ve beş dizinin diskteki sonucu iki kipte de denetlenir.
[İlerleme notu](../../otomasyon/chatgpt/codex254_ilerleme.md) kapıları ve
bozmaları listeler.

## Kalan sınırlar

- Çoklu işlem tek bitişik aralık ve normal dosyalarla sınırlı.
  Dizinler ayrı işlenir. Ctrl+C ve ZIP, çoklu seçimde F5/F6/Del
  iletisini gösterir. Liste sınırı 1.024 öğe.
- Toplu işlem önce tüm adları kontrol eder, yazarken her birini tekrar
  denetler. İşlem sırasında disk dolarsa biten adımlar geri alınmaz.
  Uygulama tamamlanan sayıyı bildirir. Bu dalgada disk dolması
  ve eşzamanlı başka bir yazıcı sınanmadı.
- Büyük belge deneyi 147.456 bayt. Düzenleyicinin 4 MiB tavanına kadar
  her boyut denenmedi. Gerçek Türkçe F donanımı sınanmadı.
  Derleyici kusuru gözlenmedi.
