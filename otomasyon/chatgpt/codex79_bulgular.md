# Dalga 79 bulguları

## LSP 3.17 ile ayrışan C davranışı

Her satır için en küçük konuşma ilgili JSON içindedir. Tekrar için `python3 tools/lsp/istemci.py --derleyici build/kemgu test/lsp_korpus/bilinmeyen.json` komutunda adı değiştirin. Aynı örneklerin hepsinde build/codegen --lsp kullanım satırıyla 1 döner, protokol yanıtı vermez. C davranışı uyumluluk hedefi olarak saklandı. Düzeltmeler ayrı gözden geçirilmeli.

- C79-001 · bilinmeyen, bilinmeyen_uri ve json_bozuk. Kimlikli bilinmeyen istekte yöntem bulunamadı (-32601) yerine sessizlik. Açılmamış URI için de yanıt yok. Bozuk JSON için -32700 yerine yalnız stderr.
- C79-002 · metin_id. hover kimliği "a" iken yanıt kimliği null.
- C79-003 · cekme. initialize içinde diagnosticProvider ilan edilir, textDocument/diagnostic için yanıt yok.
- C79-004 · erken_istek, ikinci_baslat. Başlatmadan önce workspace/symbol için -32002 yerine boş sonuç, yeniden initialize için tekrar başarı.
- C79-005 · kapanis_sonrasi. shutdown yanıtından hemen sonra süreç biter, exit beklenmez. Sonraki istek için -32600 gelmez.
- C79-006 · ad_basarili ve definition_var. İlk satırda işlev ölç tanımındaki ad [6,9) iken C [0,3) döndürür. Yeniden adlandırma anahtar kelimeyi değiştirir. Bu ayrıca bir düzenleme doğruluğu sorunudur.

## Gerçek zaman

- C79-007 · test/rt_korpus/derinlik_33.kem. En küçük zincir a0 → … → a33, her gövde bir sonrakini çağırır. `build/kemgu --checkdump --mimari arm64 test/rt_korpus/derinlik_33.kem` ve aynı dosyada `build/codegen --check --mimari arm64` ikisi de OK. wcet.h içindeki 32 çağrı sınırının üstünde RT005 görünmüyor. İç tarama sessiz. 31 ve 32 de OK.
- Sürücüler çevrim yazmaz. C tarafında WCET_MAX tanımlı olsa da bütçe denetimi yok. Belgede RT007 gelecek bütçe hatası, uygulamada satıriçi asm için eksik çevrim. Tanı kâhini değiştirilmemiş ikiliyi çalıştırır. Ek sonda wcet_islev_hesapla dönüşünü yalnız build altındaki bir kopyada yazar ve özgün tanıları da tekrar doğrular. cevrim.tsv içindeki -1 hesaplanamayan gövdedir. asm için 23, 24, 25 ve bir girdi ile dönüş dahil toplamlar 26, 27, 28. Çağrıda V1 sabit 50 artı 4 ve argümanlar kullanılır. KEMGU sürücüsünde yalnız tanı paritesi ölçülebilir.

## Komut satırı

48 satırın 44'ünde en az bir alan farklı. test/cli_korpus/fark.tsv gerekçe, farklı alanlar ve KEMGU yanıtının karmasını içerir. Aynı alandaki yeni bir değişiklik de inceleme ister. C çıktısı beklenen.json içinde [rc, stdout, stderr] olarak saklanır. Yalnız CRLF, yardım içindeki ikili yolu ve bayraksız KEMGU çıktısında doğrulanan konak üçlüsü taşınabilir hale getirilir. Windows'ta dizin ve Türkçe yol için C ölçümü yok, iki karşılaştırma bildirilerek atlanır.

- C79-008 · `--check yok.kem` ve `--check .` ile build/kemgu rc 1 ve “Kaynak okunamadi”, build/codegen rc 0 ve OK. Olmayan girdi boş dosyadan ayırt edilemiyor.
- C79-009 · `--bilinmeyen --mimari arm64 test/cli_korpus/ornek.kem` ile C rc 2 ve “Bilinmeyen bayrak”, KEMGU rc 0 ve LLVM. --ast ve --checkdump da KEMGU'da LLVM yoluna düşüyor. Bugünkü tanı karşılığı --check, düz AST karşılığı --parse.
- C79-010 · `--llvm --tip-atla --mimari arm64 test/cli_korpus/hata.kem` ile C rc 1 ve “tanimsiz tanimlayici”, KEMGU rc 0 ve IR. Girdi tek satır, olmayan adlı değişkeni döndürüyor.

## Altın dosyalar

- Linux aarch64 üzerinde lex, parse, check, cg, rt ve cli korpusları ile test/moduller birlikte 967 .kem dosyası. LSP girdileri JSON, bu ağaçta test/gomulu_korpus yok. Üç kipte 2.901 satır, 1.180.273 bayt. Seri üretim 7,238 sn, denetim 7,201 sn. Tam çıktı tablosu yalnız build altında kaldı.
- Sabit arm64 seçimi aarch64-unknown-none-elf verir. Dosya yolları depo köküne göredir. Kaynak özeti ham baytları kapsar. stdout ve stderr ayrı, yalnız CRLF satır sonu LF'ye çevrilir. Her satırda ilk 160 baytın önizlemesi bulunur. --referans ile tam farkın ilk 24 satırı tekrar ölçülerek gösterilir.
- KEMGU ile ilk ayrışma cg1_aritmetik.kem --checkdump. C tek satır OK, KEMGU 164 satır LLVM. C79-009 ile aynı davranış.
