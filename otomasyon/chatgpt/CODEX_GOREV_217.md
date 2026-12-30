# CODEX GÖREVİ 217 — Yavaş kaldığımız yeri bul: otuz gerçek iş, C ve C++ karşısında

**1.0 ölçütü: H0**.

**Neden:** Bugünkü lig 15 küçük program. 13'ünde C geçildi; ama hangi sıradan işte yavaş olduğumuzu bilmiyoruz. Yeni ve geniş bir lig, sonraki derleyici işlerinin sırasını belirler.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/lig198/`, `tests/lig202/`, `docs/drivers/codex198_bulgular.md`, `docs/drivers/codex202*`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.



**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga217` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `tests/lig217/**`, `test/altin/` (yalnız araçla), `tests/drivers/mk/217-*.mk`, `docs/drivers/codex217*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/217-*.tsv`, üretilen haritalar.

1. Otuz iş yaz: B-ağacı, kırmızı-siyah ağaç, öncelik kuyruğu, LRU önbellek, grafik (BFS, en kısa yol, topolojik), dinamik programlama (LCS, sırt çantası), Huffman, LZ4 biçimi, CRC/Adler, baytkod yorumlayıcı, ifade ayrıştırıcı, sözcüksel çözümleyici, CSV, Markdown→HTML, görüntü bulanıklaştırma, Sobel, ses karıştırma, FFT, seyrek matris, LU, k-means, karar ağacı çıkarımı, parçacık benzetimi, yaşam oyunu, sudoku, satranç hamle üretimi, büyük tam sayı çarpımı, metin farkı, dizgi arama, olay kuyruğu benzetimi.
2. Her iş üç dilde: deyimsel KEMGU, deyimsel C, deyimsel C++ (`-O3`; ayrıca C'de `-O3 -march=native`). Aynı algoritma, aynı çıktı karması. C tarafını bilerek yavaş yazma.
3. Üç boyda ölç: komut sayısı ve en az süre (`taskset`, en az 9 tekrar), tepe bellek. Oran tablosu.
4. Geride olduğumuz HER iş için kökü bul: üretilen IR/makine kodunu C ile yan yana koy, farkı tek nedene indir (sınır denetimi, dizi başlığı yeniden okuma, ayırma, vektörleşmeme, dal). Elle düzeltilmiş IR ile kazancın tavanını ölç.
5. Bulguları kazanca göre sırala: C217-NNN, en küçük örnek, önerilen genel derleyici kuralı ve güvenlik koşulu.
6. Kapı `calistir_lig217` (60 sn'den kısa): çıktı eşliği ve komut sayısı tavanı.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C217-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex217_yamalar/`.

Kapanış: `docs/drivers/codex217_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex217_ilerleme.md`, envanter `docs/drivers/codex217_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_lig217 calistir_altin_cikti calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
