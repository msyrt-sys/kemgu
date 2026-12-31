# Dalga 153 • düzenleyici ve dil sunucusu

Taban `83a33e93`. Ölçüm `python3 -B tests/lsp153/oturum.py` ile
`build/kemgu --lsp` üzerinde yapıldı. Çerçeve boyu UTF-8 bayt sayısıdır.
Konumlar sıfır tabanlı UTF-16 birimleriyle verilir. Sunucu kendini
`kemgu-lsp 0.2` olarak tanıttı.

| İşlem | initialize yanıtı | Aynı süreçte gözlenen |
|---|---|---|
| Açma, değiştirme ve kapatma | textDocumentSync 2 | Her işlem için sürüm numarasız publishDiagnostics, kapatmada boş dizi |
| Tanı çekme | diagnosticProvider yok | diagnostic isteği −32601 |
| Tamamlama | completionProvider, tetikleyici nokta | items içinde işlev ve ölç |
| Üzerine gelme | hoverProvider | Markdown içinde ölç |
| Tanıma gitme | definitionProvider | ölç bildiriminin URI ve aralığı |
| Ad değiştirme | renameProvider | ölç → bul için aynı belgede bildirim ve çağrı |
| Başvurular | referencesProvider | Bildirim ve çağrı |
| Belge simgeleri | documentSymbolProvider | ölç, S ve main |
| Çalışma alanı | workspaceSymbolProvider | main sorgusu main simgesini buldu |
| Anlamsal belirteçler | semanticTokensProvider.full | Dolu data dizisi |
| Biçimlendirme | documentFormattingProvider yok | formatting isteği −32601 |

İlan ile bu örneklerdeki yanıtlar uyumlu. Tek başına `exit` kod 1,
`shutdown` sonrası istek −32600, ardından `exit` kod 0. Bozuk JSON
stderr'e yazıldı, ardından bilinmeyen yöntem −32601 döndü. Yarım başlık
ve yarım gövde EOF'ta çıktı üretmeden kod 0 ile sonlandı.

## Tanı karşılaştırması

Her tuşta önce artımlı düzenlemenin yanıtı alındı, sonra yeni içerik
diske yazılıp ayrı süreçte `--check` çalıştırıldı. Çıkış kodu, hata sayısı,
kod, ileti ve UTF-8 bayt sütunundan hesaplanan UTF-16 konumları denetlendi.
Türkçe harf ekleme, emoji silme, noktalı virgül eksikliği ve geri alma
döngüsünde 500/500 eşleşme ve 250 tanı (T002, P090) görüldü.
Kapatma ve aynı URI'yi hatalı, sonra sağlam içerikle açma da geçti.

Komşu yan.kem içinde ölç adını değiştirince yalnız komşu için bildirim
geldi. Açık ana dosyanın eski tanısı, belgeye yeni bir didChange gidene
kadar kaldı. Yeniden denetim iki T002 verdi, geri alma ikisini de temizledi.
İki sonuç da diskteki modülü okuyan komut satırı ile aynıydı.

Başlangıç ölçümünde gönderimden tanı okumasına ortanca 1,995 ms,
p95 5,485 ms ve en yüksek 11,701 ms. İlk 20 tuştan sonra Linux VmRSS
480 örnekte 3840–5012 KiB, doğrusal eğim +2,0895 KiB/tuş.
Ek ölçümde aynı döngü 3000 tuşa uzatıldı. 3000/3000 eşleşme, 1500 tanı,
p95 5,744 ms, 2980 örnekte 3840–5432 KiB ve +0,2564 KiB/tuş ölçüldü.
Kısa koşumdaki artış aynı hızla sürmedi. Bu deney küçük sızıntıları dışlamaz.

## İstemci ve sürüm paketi

Sürüm başlatıcısı `--lsp` ile aynı süreçte sunucuya geçer. Böylece
istemci kapanırken arkada bir derleyici bırakmaz. Uzantı bildirimleri
sunucunun her belge olayı için sırayla tek yanıt üretmesine göre izler.
Zaman aşımı olan istekler reddedilir. Kapanışta shutdown yanıtı için
750 ms, exit sonrasında süreç kapanışı için 750 ms beklenir.
Oturum içinde en çok iki yeniden başlatma yapılır. Başlatıcı yoksa
ilk hatada tek ileti gösterilir.

**C153-001 • komşu dosyanın tanıları.** Sunucu komşu değişikliğinden sonra
açık tüketiciyi kendiliğinden güncellemiyor. Yeniden üretim için
`python3 -B tests/lsp153/oturum.py Sunucu.test_komsu` çalıştır.
Yan dosyada `genel işlev ölç() -> tam32 { ver 7; }` varken ana dosyayı aç.

```kemgu
kullan yan::{ölç};
işlev main() -> tam32 { ver ölç(); }
```

Yan dosyada ölç yerine başka yazıp kaydet ve didChange gönder. Ana dosya
için yeni bildirim sayısı 0, son tanı listesi boş. Aynı anda ana dosyada
`--check` çıkışı 1, T002 iki adet. Ana dosya yeniden incelendiğinde
iki tanı da geliyor. Bu, ilan edilmiş bir bağımlılık izleme sözleşmesinin
ihlali olarak değerlendirilmedi. İstemci, komşu kaydedilince açık belgeleri
sunucuda kapatıp bellekteki son sürümleriyle tekrar açıyor.

Tek başına VSIX üretimi için depo kökünde `python3 -B tools/surum/vsix.py build/kemgu.vsix`
çalıştırılır. Ölçülen 21.100 baytın SHA-256 özeti
`c433ed50a25b6434f1dff6808400672ddc6e4e8283b20073dcb4722e77248c15`.
İki ayrı dil arşivinde aynı VSIX yer aldı. Arşivi kuran deneme
depo okuması kapalıyken iki kılavuz komutunu ve düzenleyici örneklerinden
ayrıştırdığı üç sunucu çağrısını çalıştırdı. VS Code arayüzü, Vim,
Emacs ve Helix denenmedi. Sahte VS Code arayüzü gerçek sunucu ile sınandı.

## Sabotaj kanıtı

`python3 -B tests/lsp153/sabotaj.py` her satır için istemciyi ayrı bir
süreçte, geçici kopyada sınar. Önce Node sözdizimi denetimi geçer.
Sonra yalnız beklenen testi çalıştırır. Her satırda çıkış 1 ve tek
`not ok` görüldü.

| Bozulan kural | Kırılan Node testi |
|---|---|
| UTF-16 istek sütununu bir azalt | 2 · gerçek sunucu |
| Tanı listesini boşalt | 2 · gerçek sunucu |
| Bildirimin sürümünü yok say | 3 · eski tanı |
| Yolda sürümü değişen tanımı kabul et | 3 · eski tanı |
| exit sonrasında 5 saniye bekle | 5 · asılı kapanış |
| Üçüncü yeniden başlatmaya izin ver | 4 · düşme |
| Tanım yerine imleç konumunu döndür | 2 · gerçek sunucu |
| Adı sabit yanlış metinle değiştir | 2 · gerçek sunucu |
| Çalıştırma yerine denetleme yap | 7 · komutlar |
| Güven denetimini kaldır | 6 · güven |
| Komşu kaydedilince yenilemeyi kaldır | 3 · eski tanı |
| exit yöntemini değiştir | 3 · kapanış sırası |
| Aynı okumadaki ikinci çerçeveyi at | 1 · parçalı UTF-8 |

Kaydetme satırı ilk denemede rc 0 verdi. Önceki iki iletinin de kapatma
ve açma olması bu kaybı örtüyordu. Test artık kaydetmeden sonraki
iletileri ve URI'yi denetliyor. Aynı bozma tekrarında rc 1 verdi.

Üç ek deneme yapıldı. Üretilen gramerde eşleş sözcüğünün üç oluşumu
kaldırıldığında `Paket.test_gramer` için sağlam, bozuk, geri alınmış
sırasıyla 0, 1, 0 ölçüldü. ZIP son kaydının kesilmesi BadZipFile,
istemci baytının değiştirilmesi CRC hatası verdi. İkisi de
`tests/lsp153/paket.py` içinde kalıcı olumsuz testtir.

## Kapının kapsamı

`make -j2 -f Makefile -f tests/drivers/mk/153-editor.mk calistir_editor153`
gerçek sunucuyu, gramer ve bildirimleri, paketi ve istemciyi sınar.
Paketli giriş noktası denemesi VSIX'i geçici dizine açar, yalnız o kopyaya
sahte vscode modülünü verir. Gerçek başlatıcıyla on komşu kaydı boyunca
iki T002 ve boş liste dönüşümlü gözlenir. Sonra iki görev aynı başlatıcıya
verilir. Bu kontrol kullanıcı ayarlarına erişmez.

Sürücü alt yapımında calistir_surum143 bu kapıyı da ister. Make
veritabanı okumasında 153 dosyası dışarıda bırakıldığında kısa takım
384, dahil edildiğinde 385 kapı. Tek fark calistir_editor153.
Geniş ve dayanıklılık grupları iki okumada da 441 ve 44 kapı.
Tabandaki üretilmiş harita 381, 441 ve 43 gösteriyordu.
