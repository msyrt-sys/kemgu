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
