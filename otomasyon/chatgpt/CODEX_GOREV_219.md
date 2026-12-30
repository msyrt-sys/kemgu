# CODEX GÖREVİ 219 — Derleyici doğruluğu: hız kuralları açıkken ve kapalıyken aynı sonuç, büyük ölçekte

**1.0 ölçütü: H1 / H3**.

**Neden:** Yeni hız kurallarında iki sessiz yanlış sonuç bulundu ve onarıldı: 32 bitte sarmış döngü koşulu ve yöntem çağrısıyla değişen sayaç. İkisi de üretecin yazmadığı biçimlerdi. Üreteci genişletip benzerlerini bulmak istiyoruz.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/lig680/` (uretec.py, rastgele.py, boz.py), `tests/lig211/`, `test/uretken*` ya da `tools/` içindeki `uretken`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Derleyicide onarım yapma: bulguyu en küçük örneğe indir, beklenen ve çıkan değeri yaz.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga219` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `tests/eslik219/**`, `tests/lig680/**` (yalnız yeni biçim), `tools/uretken*`, `tests/drivers/mk/219-*.mk`, `docs/drivers/codex219*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/219-*.tsv`, üretilen haritalar.

1. Üreteç: döngü biçimlerinin çarpımı (sayaç tipi, artan/azalan, adım, iç içe, `için`/`iken`, erken `ver`) × değeri değiştirme yolu (atama, `&değişken`, yöntem alıcısı, kapanış, yapı alanı, küresel, takma ad, generic, özellik varsayılan gövdesi, `eşleş` bağı) × tip (dtam8…tam64, kesirli32/64) × uç değer.
2. Karşılaştırma dörtlü: kurallar açık -O3, açık -O0, kapalı (`gerçekzamanlı` işlev ekleyerek) -O1, denetleyicili derleme. Çıktı ve panik iletisi aynı olmalı.
3. En az 50 bin program; hangi kuralın kaç programda gerçekten devreye girdiğini say. Hiç girmeyen kural ölçülmemiştir: üreteci o kurala yönelt (özellikle D-1680 şerit, D-1629 maske ağacı, `tur_*` kapalı bölge).
4. Farkları otomatik küçült (satır, ifade, sabit düşürerek).
5. x86_64 çıktısı: aynı IR'ın iki hedefte kural izleri eşit mi; farkın nedeni.
6. Kapı `calistir_eslik219` (60 sn): sabit tohumlar; her kural için en az bir isabet.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C219-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex219_yamalar/`.

Kapanış: `docs/drivers/codex219_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex219_ilerleme.md`, envanter `docs/drivers/codex219_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_eslik219 calistir_lig680 calistir_lig211 calistir_uretken calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
