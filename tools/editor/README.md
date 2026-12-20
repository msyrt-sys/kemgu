# KEMGU editör desteği

Depo kökünde `cp -R tools/editor/vscode-kemgu ~/.vscode/extensions/`
komutunu çalıştırın. Hedef dizin yoksa önce `mkdir -p ~/.vscode/extensions`
kullanın. VS Code penceresini yeniden yükleyip bir `.kem` dosyası açın.
Dil adı KEMGU olmalı. `işlev`, `yapı`, `eşleş`, `sonuç` ve `seçimlik`
yazıp önerilerden bir parçacık seçin. Çıkarmak için kopyalanan klasörü
uzantılar dizininden taşıyın ve yeniden yükleyin.

Renkler, yorumlar, girinti ve parçacıklar derleyici olmadan çalışır.
Tanılar için güvenilir çalışma alanında `make build/kemgu` ile derleyin,
kullanıcı ayarlarında `kemgu.serverPath` değerini bu ikilinin **mutlak**
yoluna ayarlayıp pencereyi yeniden yükleyin. Boş değer LSP'yi kapatır.
İstemci yalnız yerel `kemgu --lsp` sürecine açık KEMGU belgelerini gönderir.
Açma, tam metin değişikliği, kapatma ve yayımlanan tanılar desteklenir.
Tamamlama ve yeniden adlandırma bu asgari istemciye bağlı değildir.
Harici npm paketi gerekmez. Uzantı yayımlanmadı.

## Yenileme ve denetim

Depo kökünde sırayla çalıştırın.

```sh
make build/kemgu
python3 -B tools/editor/sozcuk_uret.py
python3 -B tools/editor/gramer_uret.py
make calistir_editor_gramer
make build/codegen
EDITOR_SELF=1 make calistir_editor_gramer
```

Sözcükler `src/anahtar_kelime.c`, `src/tip_kontrol.c` ve `src/ifade.c`
ile C lexer ölçümlerinden gelir. İki gramer kopyası aynı komutla üretilir.
Python kâhini yalnız kullanılan TextMate kurallarını yorumlar. C'nin
atladığı aralıklarda yorum sınırlarını ayrı tarar. Geçersiz belirteçler
renk sınıfı karşılaştırmasının dışındadır. Kaynak konumları UTF-8 bayt,
LSP konumları UTF-16 kod birimidir. Windows'ta yerel Python ve
`build/kemgu.exe` kullanılır. VS Code ve Oniguruma ile görsel deneme
ayrı bir doğrulamadır.
