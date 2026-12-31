# CODEX GÖREVİ 222 — Geliştirici araçları: biçimleyici, editör, sınama ve paket akışı

**1.0 ölçütü: H8**.

**Neden:** Dil hızlı ama günlük kullanım araçları dağınık. 1.0'da tek komutla kurma, biçimleme, sınama, başarım ölçümü ve editör desteği beklenir.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex168*`, `tests/lsp168/`, `editor/`, `test/kullanici/bicimle.kem`, `test/kullanici/paket.kem`, `belgeler/KEMGU_1.0_Hedefi.md` H8.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

`editor/**` bu dalgada izinlidir.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga222` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `editor/**`, `tools/arac222/**`, `test/kullanici/bicimle.kem`, `test/kullanici/paket.kem`, `test/kullanici/dene*.kem`, `tests/arac222/**`, `belgeler/araclar*`, `tests/drivers/mk/222-*.mk`, `docs/drivers/codex222*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/222-*.tsv`, üretilen haritalar.

1. Ölçüm: editör sunucusunun açılış, tuş vuruşu sonrası tanı ve tamamlama gecikmesi (100, 1000, 10000 satır); en pahalı üç yolu istemci/araç tarafında azalt, derleyicide gerekiyorsa yama önerisi yaz.
2. Biçimleyici: bütün depodaki `.kem` dosyalarında ikinci koşu değişiklik yapmaz, biçimlenen dosyanın derlenmiş çıktısı aynı kalır; yorum ve boş satır korunur.
3. Sınama aracı: `dene_` ile başlayan işlevleri bulup koşan, süreyi ve ilk farkı gösteren küçük araç (KEMGU ile yazılmış).
4. Paket akışı: yeni proje, bağımlılık (yalnız yerel klasör), derleme, sınama; bozuk ve döngülü bağımlılıkta anlaşılır ileti.
5. Söz dizimi renklendirme ve kod parçacıkları dilin 46 anahtar sözcüğüyle güncel; kapı sözcük listesini derleyiciden okur.
6. Bir sayfalık araç kılavuzu, örnekleri koşan sınamayla.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C222-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex222_yamalar/`.

Kapanış: `docs/drivers/codex222_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex222_ilerleme.md`, envanter `docs/drivers/codex222_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_lsp168 calistir_uyg192 calistir_arac222 calistir_belge154 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
