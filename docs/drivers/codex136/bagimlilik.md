# Tanı tüketicileri

| Tüketici | Neyi okuyor | Etki |
|---|---|---|
| calistir_altin_cikti, tools/altin/cikti.py | test/altin/cikti.tsv içindeki insan kipinde stdout ve stderr özeti, tanı kipinde yalnız --checkdump | İnsan özetlerini yeniden ölç. İleti tablosunun satır kalıbı da denetleniyor. |
| calistir_cli_kahin, tests/derleyici/cli_kahin.py | test/cli_korpus/beklenen.json içindeki çıkış, stdout ve stderr | İletiyi ve girintiyi birebir bekliyor. |
| calistir_lsp_kahin, tools/lsp/kos.py | test/lsp_korpus altındaki JSON oturumlarının her alanı, jokerler hariç | message da eşleşmeli. code, range, severity değişmez. |
| calistir_c_mirasi, tools/altin/miras.py | test/c_mirasi içindeki LSP oturumu ve beklenti.tsv kaynak özeti, tanıda kod ve konum | JSON değişirse dosyanın özeti de değişir. |
| tools/editor/vscode-kemgu/extension.js 88–96 | message gösterimi, code ve range aktarımı | Metinden kod çıkarmıyor. Editör testleri ileti biçiminden bağımsız. |
| tools/derleme/tani123.py, test/tani_korpus123/ilk.tsv | Başlık, eksik modül, yakın ad, T001 tip çifti, P010/P051/P220/P319, T007, L013 son işaret, özet satırı | Kod ve belirli metin parçaları. TSV'de tetikleyici satır var. |
| tests/girdi98/ortak.py ve kapi.py | hata başlığı ile sonraki konum satırı, T047 adının yeri, P318 metni, NUL açıklaması ve iki satırlı T002 | Kod, biçim ve alt dizgi. girdi98.patch bu beklentileri günceller. |
| tools/belge/tani_dizini.py ve dil_uret.py | tani_metni gövdesindeki tek satırlık kurallar ve tani_nedenleri.tsv | Dil dizini ve kitap tanı dizini üretilir. |
| tools/belge/ornek_denetle.py, dil_denetle.py, ornek129.py | Kitap ret etiketinde kod ve hata başlığı, tanımda ayrıca satır, 129'da kod:satır | Sözcükler sabitlenmez. #hata için izlenen belgelerdeki eşleşme belgeler/stdlib/sonuc.md içindeki bölüm bağlantısıdır. |
| tools/derleme/inceleme.py, dilsinama110.py, oneri121.py, tests/birim96/ret.py, tools/kapi/u045_tavan.py | Başlıkta kod, incelemede ayrıca satır, sonuncuda T045 sayısı | Başlık ve ok satırı korunur. |
| tools/altin/sonuc.py, tools/derleme/bozma_taramasi.py, deney126.py, garanti.py, kucult.py, modul_cifti.py, uretken.py, tools/kural, tests/derleyici/rt_kahin.py | Düz döküm, kod veya konum | LLVM aşamasının ayrı codegen hatasi öneki sonuç ölçümünde anlamlıdır. |
| tools/kural/isaretle.py | Tanı ekleyen çağrılar, yardımcı adları ve sabit kaynak kalıpları | kural.patch üç yardımcıdan çağıranın numarasını geçirir. |
| test/codegen_bootstrap_harness.sh, check_kapisi.sh, arayuz_harness.sh, alan_uyari_harness.sh, stdlib_ithal_harness.sh, gorev_rho_harness.sh | Düz döküm veya çıkış | İlk betik stderr'i de kuşaklar arasında karşılaştırır. |

Tarama kapsamı izlenen kaynaklar, tarifler, örnekler ve JSON beklentileri.
Arama terimleri --checkdump, hata[, publishDiagnostics, tani_metni,
ret, #hata ve eski metinler. Tarihçe günlükleri kapsam dışı.
