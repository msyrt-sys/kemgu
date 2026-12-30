# CODEX GÖREVİ 248 — Masaüstü: açılış süresi ve bellek

**1.0 ölçütü: H4**.

**Neden:** Çizim hızlandı. Açılıştan ilk ekrana süre, uygulama açma süresi ve boştaki bellek için güncel sayı yok.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex231_bulgular.md`, `docs/drivers/codex240_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

x86 masaüstü imajı 1.572.864 bayt sınırına çok yakın: imajı BÜYÜTME, küçült. Görünen piksel aynı kalır.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/fs/`, `drivers/ag/`, `drivers/nvme/`, `drivers/usb/`, `drivers/virtio/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga248` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `test/kullanici/**`, `drivers/ekran/**`, `tests/masa248/**`, `tests/drivers/mk/248-*.mk`, `docs/drivers/codex248*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/248-*.tsv`, üretilen haritalar.

1. Ölçüm: çekirdekten ilk masaüstü karesine, altı uygulamanın açılması, boşta ve altı uygulama açıkken bellek; iki mimari.
2. Açılışta ertelenebilecek işleri ilk kullanıma ertele.
3. Uygulama başına bellek: büyük sabit tablolar ve çift tamponlar.
4. Bin kez aç-kapa sonrası bellek düz kalmalı.
5. Piksel eşliği: bütün altın ekranlar aynı.
6. Kapı `calistir_masa248` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C248-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex248_yamalar/`.

Kapanış: `docs/drivers/codex248_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex248_ilerleme.md`, envanter `docs/drivers/codex248_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_masa248 calistir_masa231 calistir_masa240 calistir_x86_masa100 calistir_x86_akicilik89 calistir_masa139 dalga43-kilit calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
