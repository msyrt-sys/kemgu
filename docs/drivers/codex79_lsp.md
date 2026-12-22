# C sunucusunun dış sözleşmesi

Kaynak src/lsp.c ve test/lsp_korpus. Her JSON ayrı süreçtir. Python istemci UTF-8 gövdenin bayt uzunluğunu hesaplar. C, harfe duyarsız Content-Length okur, son değeri kullanır, CRLF veya LF kabul eder. Eksik veya pozitif olmayan uzunluk oturumu sonlandırır. EOF kısa gövdeyi ayrıştırmaya verir. Bozuk JSON yalnız stderr'e yazılır (C79-001). Çıkış normalde 0. Veri içindeki $ham başlık dahil metin, parca tek yazımın üst sınırı, son girdi sonu, tekrar sayacı $sayi sıfırdan, $surum ikiden başlar. $satir, adet ve son büyük belgeyi kurar. Beklentide yalnız {"$joker":true} alan değerini serbest bırakabilir. Bugünkü kayıtların tümü kesindir.

Her yanıt jsonrpc 2.0 ve id taşır. initialize ve shutdown tamsayı ve metin, diğerleri yalnız tamsayı kimliğini korur, kalanı null olur (C79-002). Bilinmeyen yöntem, eksik method veya açılmamış URI sessizdir (C79-001). textDocument altında params.textDocument.uri belgeyi seçer. position.line ve character sıfır tabanlıdır, sütun UTF-16 birimidir. Yoksa (0,0) alınır.

|Yöntem|Girdi ve C yanıtı|
|---|---|
|initialize|params yok sayılır. serverInfo kemgu-lsp 0.2. capabilities içinde textDocumentSync 2, hoverProvider, definitionProvider, documentSymbolProvider, referencesProvider, renameProvider ve workspaceSymbolProvider true, completionProvider.triggerCharacters yalnız nokta. semanticTokensProvider aşağıda. diagnosticProvider.interFileDependencies ve workspaceDiagnostics false, textDocument/diagnostic yanıtsız (C79-003).|
|initialized|İşlem yok. Başlatma sırası denetlenmez (C79-004).|
|shutdown, exit|İlki null verip döngüyü bitirir. Sonraki istek okunmaz (C79-005). Tek başına exit yanıtsız, rc 1.|
|textDocument/didOpen|textDocument.text yoksa sessiz. URI başına tam içerik ve yeni analiz. languageId ve version denetlenmez.|
|textDocument/didChange|contentChanges sırasıyla uygulanır. text yoksa öğe atlanır. range.start/end yokluğunda tam metin. rangeLength kullanılmaz. Hiç değişiklik yoksa sessiz.|
|textDocument/didClose|Boş tanı dizisi, belge silinir. Açma ve değişiklikte de textDocument/publishDiagnostics ile params.uri ve diagnostics dizisi gelir. Her tanı range (bir birim), severity 1, code, source kemgu ve message taşır.|
|textDocument/hover|Konumda üst düzey adı çözerse contents.kind markdown ve value ile ad ve kategori, aksi halde null.|
|textDocument/definition|Aynı aramada uri ve range veya null (C79-006).|
|textDocument/references|Aynı belgede aynı adın konum dizisi, hedef yoksa null. context.includeDeclaration varsayılan true.|
|textDocument/rename|position ile seçilen üst düzey ad için newName. changes altında URI başına range ve newText düzenlemeleri (C79-006). Tek hata kodu -32803. message sırasıyla imleçte ad yok, yerel ad, geçersiz ad, çakışma veya bellek.|
|textDocument/completion|isIncomplete false, items içinde label ve kind 14 anahtarlar, ardından detail kategorili işlev 3, yapı 22, özellik 8, sabit 21, çeşit 13.|
|textDocument/documentSymbol|name, detail, kind, range, selectionRange, bileşiklerde children. İşlev, sabit, yapı ve alanları, çeşit ve üyeleri, özellik ve yöntemleri, modül ve üyeleri.|
|textDocument/semanticTokens/full|full true, legend.tokenTypes sırası keyword, string, number, operator, variable. tokenModifiers boş. data beşlileri satır farkı, sütun farkı (yeni satırda mutlak), uzunluk, tür, 0.|
|workspace/symbol|Açık belgelerde query ASCII küçük harfle alt dize, boşsa hepsi. name, kind (işlev 12, sabit 14, yapı 23, çeşit 10, özellik 11), location.uri ve range.|

Bellek kontrolünde 200 değişimin ilk 20'si ısınmadır. Linux'ta sonraki 180 RSS örneğinin açıklığı en çok 2 MiB olabilir. Son sembol f199 ayrıca doğrulanır. Bu kısa oturum küçük sızıntıları dışlamaz.
