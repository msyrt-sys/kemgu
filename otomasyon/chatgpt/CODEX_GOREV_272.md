# CODEX GÖREVİ 272 — Kapıların yük altında güvenilirliği

**1.0 ölçütü: H7**.

**Neden:** Paralel tam takımda yeşil olan kapılar yük altında kırmızı dönüyor (son koşu: kilavuz137, masa_eslik117, arm_girdi89, onbellek193, onbellek197, arm_masa103, arm_surucu_ssh, bm_x86_usb_ag, dizin212). Her biri yeniden koşu ve elle inceleme istiyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex257_bulgular.md`, `docs/drivers/codex243_bulgular.md`, `tools/kapi/takim182.py`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Hiçbir denetim, eşik ya da bozma zayıflatılmaz ve genel süre sınırı büyütülmez; duvar saati yerine ilerleme ya da konuk sayacı ölçülür. Takılan konuk yine hızla kırmızı olmalı. Yük üretici en çok 8 süreç, en çok 60 saniye.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `runtime/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga272` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `tests/**`, `tools/kapi/**`, `test/olcum/agirlik182.tsv`, `tests/drivers/mk/272-*.mk`, `docs/drivers/codex272*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/272-*.tsv`, üretilen haritalar.

1. Dokuz kapıyı boşta ve sınırlı yük altında beşer kez koş; kırılma nedenini sınıfla.
2. Duvar saatine bağlı beklemeleri 257 yöntemine çevir.
3. Ortak kaynak çakışmaları: port, geçici yol, imaj.
4. Aynı sınıftaki başka kapıları tara, ilk onunu düzelt.
5. Önce/sonra kırılma oranı.
6. Kapı `calistir_yuk272` (45 sn): benzetim saatiyle yavaş ama ilerleyen konuk yeşil, duran konuk kırmızı.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C272-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex272_yamalar/`.

Kapanış: `docs/drivers/codex272_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex272_ilerleme.md`, envanter `docs/drivers/codex272_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_yuk272 calistir_bekle257 calistir_takim182 calistir_takim243 calistir_kilavuz137 calistir_masa_eslik117 calistir_onbellek193 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
