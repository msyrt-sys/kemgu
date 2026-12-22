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

## Tohum ve geçiş

Üç hedefin üretimi 7,26 sn. Konakta ayrı doğrulama 4,35 sn. clang ve opt 18.1.3. Geçici kök yalnız Git indeksinden alınan codegen.kem, konak.kem.in ve dört çalışma zamanı dosyasından kuruldu. Üretilen konak.kem o kökte kaldı. Yabancı hedeflerde önce ilgili hedef varsayılanını taşıyan yerli ikili üretildi. Üçlü doğrudan bu ikiliden çıktı. IR elle değiştirilmedi.

|Hedef|Ham bayt|gzip bayt|Ölçüm|
|---|---:|---:|---|
|aarch64-unknown-linux-gnu|4.434.482|645.912|Aşama 1 ve 2 aynı, SHA-256 d5bbfacb252d9c80a96a69bd699fd7166e2e3b5cd944402aaaf18f84b95a003c|
|x86_64-pc-linux-gnu|4.434.472|645.955|Üçlü ve opt -passes=verify|
|x86_64-pc-windows-gnu|4.434.389|645.934|Üçlü ve opt -passes=verify|

Yabancı ikililer çalıştırılmadı. Doğrulama girdisindeki karma güvenilen bir kaynaktan gelmeli. Prova kendi ürettiği tohumu kullanır.

### C bağımlılık envanterinin kapsamı

Doğrudan kullanım, birim sınaması veya ilgili betiğe başvuru sayıldı. Kök ve sürücü makefile'ları birlikte okunur. Bağımlılıkların bütün üst hedefleri tekrar sayılmaz. Kayıtlar hedef ya da betik başına bir satırdır. Tür ve geçiş önerisi statik sınıflandırmadır. Çalışma zamanında oluşturulan yolları bütünüyle belirleyemez.

- Metin taraması 766 hedef, make -pn 804 hedef, kesişim 756, birleşim 814. Betik ve C test kaynağı 240, toplam 1.054 kayıt. Yeniden üretim bayt bayt aynı.
- Yalnız make tarafındaki 48 hedef açılmış bölüm ve tur adları. Yalnız metin tarafındaki 10 kayıt üç desen, all, test, build/kemgu, build/test_lexer, _dalga61-ek, _dalga61-qemu ve dalga44-intel-onkosul. Bunlar tarife göre filtrelenmeyen önkoşul satırlarını ve nesne listelerini de içerir.
- 64 birim testi, 777 fark kâhini, 208 üretim aracı, 5 yalnız ad. C ile self birlikte anıldığında fark kâhini sınıfı iki bağımsız koşuyu da kapsar.

## Claude için tekrar

Komutları depo kökünde çalıştırın. KEMGU'nun eksik modlarında karşılaştırma komutlarının kırmızı olması beklenir.

```sh
make -j8 build/kemgu build/codegen
make calistir_lsp_kahin calistir_rt_kahin calistir_cli_kahin calistir_altin_denetim calistir_tohum_prova
python3 -B tools/lsp/kos.py --derleyici build/codegen
python3 -B tools/lsp/istemci.py --derleyici build/kemgu test/lsp_korpus/tani_utf16.json
python3 -B tests/derleyici/rt_kahin.py --derleyici build/codegen --self
python3 -B tests/derleyici/cli_kahin.py --derleyici build/kemgu --aday build/codegen
set -- test/lex_korpus test/parse_korpus test/check_korpus test/cg_korpus test/rt_korpus test/cli_korpus test/moduller
python3 -B tools/altin/uret.py --derleyici build/kemgu --tablo build/altin.tsv "$@"
python3 -B tools/altin/denetle.py --derleyici build/codegen --referans build/kemgu --tablo build/altin.tsv "$@"
tools/tohum/uret.sh
tools/tohum/dogrula.sh build/tohum/codegen.aarch64-unknown-linux-gnu.ll d5bbfacb252d9c80a96a69bd699fd7166e2e3b5cd944402aaaf18f84b95a003c
python3 -B tools/tohum/envanter.py --cikti build/c_bagimlilik.tsv
```

Örnekteki karma bu ölçümün AArch64 Linux tohumu içindir. Tam korpusun son C sürümüyle dondurulması ve tohumun yayımlanması Claude'a bırakıldı.

## Önerilen LOOP metni

H1 a/b/c/e için beş kapı eklendi. C'nin LSP davranışı ve RT tanıları donduruldu. Komut satırının bilinen farkları alan ve içerik bazında izleniyor. Altın tablo üretimi ve src olmadan tohum sabit noktası doğrulandı. Açık işler C79 bulguları, KEMGU modlarının tamamlanması, son C arşivi ve nihai dondurma.

## 1.0 sonrası

Ek kapsam önerisi yok.

## Paralel denetim

Üretim ve denetim komutları varsayılan olarak dört dosyayı aynı anda işler. --is 1 ile seri çalışır. Son ölçümde 1/4/8 işçide 2.901 satırlık tablolar ve adayın ilk fark raporları birebir eşitti. Denetim 8,005/2,400/1,798 sn sürdü. Bu ölçümdeki yük ilk seri ölçümden farklıdır.

## Açık doğrulama

Açılış süresi kapısı tam takımda ve iki bağımsız tekrarda eşiği aştı. Konak medyanları ve çekişme sayıları ilerleme notunda. Ölçüm sırasında sessiz ortam sağlanamadığından neden belirlenemedi. H1 kapılarında süre aşımı yok.
