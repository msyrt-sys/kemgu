# CODEX GÖREVİ 221 — Derleyici kusurları için hazır yama: geçersiz IR, derleyici paniği, yanlış ret

**1.0 ölçütü: H1 / H2**.

**Neden:** LOOP.md'de küçük ama eski kusurlar birikti. Derleyicide aynı anda tek dalga çalışır (şimdi 214); bu yüzden sonuç YAMA DOSYASI olarak teslim edilir, Claude inceleyip uygular.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce LOOP.md içinde yalnız şu satırlar (`grep -n`): G398 G400 G411 G412 G414 G415 G417 G418 G419 G420 G421 G422 G423 G424 G427 G520 G523 G524.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**YÖNTEM:** `selfhost/codegen.kem`i yalnız DENEME için kendi ağacında değiştirebilirsin; her kusur için `docs/drivers/codex221_yamalar/Gnnn.patch` üret, sonra kaynağı `git checkout -- selfhost/codegen.kem` ile geri al. Commit'lerde `selfhost/` DEĞİŞMEZ. Bellek güvenliği, sahiplik, ömür ve görev kurallarını (G006, L0xx, DRF, T022) GEVŞETEN yama yazma: öyle bir kusurda yalnız neden ve seçenekleri yaz.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga221` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `docs/drivers/codex221_yamalar/**`, `tests/yama221/**`, `tests/drivers/mk/221-*.mk`, `docs/drivers/codex221*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/221-*.tsv`, üretilen haritalar.

1. Her kusuru yeniden üret; kapanmış olanı sınamasıyla birlikte "kapalı" yaz.
2. Kök neden: aynı köke bağlı kusurları birleştir (G412, G417, G421 olasılığı var). Bir kök için tek yama.
3. Her yama için: en küçük geçerli örnek (yeni davranış), en yakın GEÇERSİZ örnek (hâlâ reddedilmeli), çalışma sonucu, yamayı geri alınca kırmızı olan sınama.
4. Yama uygulanınca: `calistir_codegen_bootstrap calistir_check_kapisi calistir_kural_korpus calistir_altin_cikti calistir_altin_sonuc calistir_uretken` sonucu; bütün depodaki `.kem` dosyalarında kabul/ret farkı listesi (beklenen: yalnız hedeflenen).
5. Yamaların birlikte uygulanabilir bir sırası ve birleşik sonuç.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C221-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex221_yamalar/`.

Kapanış: `docs/drivers/codex221_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex221_ilerleme.md`, envanter `docs/drivers/codex221_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_yama221 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
