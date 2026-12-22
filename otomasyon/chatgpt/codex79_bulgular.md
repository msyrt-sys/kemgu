# Dalga 79 bulguları

## LSP 3.17 ile ayrışan C davranışı

Her satır için en küçük konuşma ilgili JSON içindedir. Tekrar için `python3 tools/lsp/istemci.py --derleyici build/kemgu test/lsp_korpus/bilinmeyen.json` komutunda adı değiştirin. Aynı örneklerin hepsinde build/codegen --lsp kullanım satırıyla 1 döner, protokol yanıtı vermez. C davranışı uyumluluk hedefi olarak saklandı. Düzeltmeler ayrı gözden geçirilmeli.

- C79-001 · bilinmeyen, bilinmeyen_uri ve json_bozuk. Kimlikli bilinmeyen istekte yöntem bulunamadı (-32601) yerine sessizlik. Açılmamış URI için de yanıt yok. Bozuk JSON için -32700 yerine yalnız stderr.
- C79-002 · metin_id. hover kimliği "a" iken yanıt kimliği null.
- C79-003 · cekme. initialize içinde diagnosticProvider ilan edilir, textDocument/diagnostic için yanıt yok.
- C79-004 · erken_istek, ikinci_baslat. Başlatmadan önce workspace/symbol için -32002 yerine boş sonuç, yeniden initialize için tekrar başarı.
- C79-005 · kapanis_sonrasi. shutdown yanıtından hemen sonra süreç biter, exit beklenmez. Sonraki istek için -32600 gelmez.
- C79-006 · ad_basarili ve definition_var. İlk satırda işlev ölç tanımındaki ad [6,9) iken C [0,3) döndürür. Yeniden adlandırma anahtar kelimeyi değiştirir. Bu ayrıca bir düzenleme doğruluğu sorunudur.
