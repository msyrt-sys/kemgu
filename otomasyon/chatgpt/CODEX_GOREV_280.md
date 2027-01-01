# CODEX GÖREVİ 280 — İlk proje: şablon, sınama, belge

**1.0 ölçütü: H3**.

**Neden:** Yeni gelen biri proje kurar, sınama yazar, belge üretir ve paylaşır. Zincirin tamamı tek seferde sınanmadı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex252_bulgular.md`, `docs/drivers/codex266_bulgular.md`, `docs/drivers/codex263_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Yalnız kurulu arşivden, depo dışı temiz dizinde çalış. Dış ağ ve paket indirme yok.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/codegen.kem`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga280` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `selfhost/` içindeki araçlar (codegen.kem hariç), `ornekler/**`, `belgeler/` içindeki dil kılavuzları, `tests/proje280/**`, `tests/drivers/mk/280-*.mk`, `docs/drivers/codex280*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/280-*.tsv`, üretilen haritalar.

1. Arşivi aç, proje kur, derle, çalıştır, sına, belge üret: her adımın süresi ve iletisi.
2. Üç proje: komut satırı aracı, kitaplık, çok modüllü program.
3. Yanlış kullanımda on beş senaryo.
4. Artımlı derleme: tek dosya değişince.
5. Kılavuzdaki her komut gerçekten koşsun.
6. Kapı `calistir_proje280` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C280-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex280_yamalar/`.

Kapanış: `docs/drivers/codex280_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex280_ilerleme.md`, envanter `docs/drivers/codex280_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_proje280 calistir_tutar266 calistir_paket263 calistir_ilkgun159 calistir_basvuru260 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
