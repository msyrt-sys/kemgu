# CODEX GÖREVİ 255 — Dil sunucusu ve biçimleyici

**1.0 ölçütü: H6**.

**Neden:** Kurulum paketi VS Code ayarlarını getiriyor. Büyük dosyada yanıt süresi ve eksik özellikler ölçülmedi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/drivers/mk/168-*.mk`, `docs/drivers/codex168_bulgular.md`, `tools/kurulum/`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Biçimleyici programın anlamını değiştirmez: önce/sonra IR aynı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `runtime/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga255` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `tools/lsp/**`, `tools/bicim/**` (ya da bu araçların gerçek dizini), `tools/kurulum/**`, `tests/lsp255/**`, `tests/drivers/mk/255-*.mk`, `docs/drivers/codex255*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/255-*.tsv`, üretilen haritalar.

1. Ölçüm: 100, 1000 ve 40.000 satırda açma, tuş başına tanı, tamamlama, tanıma git.
2. Artımlı yenileme.
3. Tamamlama, imza yardımı, yeniden adlandırma, bütün başvurular.
4. Biçimleyici: iki kez çalıştırınca aynı çıktı, bütün depoda anlam eşliği.
5. Bozuk ve yarım dosyada çökmeme: 20 bin rastgele düzenleme.
6. Kapı `calistir_lsp255` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C255-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex255_yamalar/`.

Kapanış: `docs/drivers/codex255_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex255_ilerleme.md`, envanter `docs/drivers/codex255_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_lsp255 calistir_lsp168 calistir_kurulum244 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
