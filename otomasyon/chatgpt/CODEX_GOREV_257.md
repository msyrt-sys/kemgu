# CODEX GÖREVİ 257 — Sabit süreli beklemeler: masaüstü ve seri sınamaları

**1.0 ölçütü: H7**.

**Neden:** Yavaş ya da yüklü makinede masaüstü ve kabuk kapıları 12–20 saniyelik sabit sınırla düşüyor (`bekle.BeklemeAsimi`), aynı kapılar yalnız koşunca yeşil. Yalancı kırmızı her takımda saatler kaybettiriyor.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `tests/` içindeki `bekle.py`, `tests/drivers/mk/108-masa.mk`, `102`, `103`, `127`, `135`, `137`, `139`, `89`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Amaç yanlış kırmızıyı bitirmek, gerçek takılmayı gizlemek değil. Sınır konuğun ilerlemesine bağlanır: konuk ilerledikçe bekle, ilerleme durunca kısa sürede kırmızı. Ekran ve seri beklentileri aynı kalır. Hız ölçen kapıların hız sınırı değişmez.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `runtime/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga257` dalının ilk commit'i (taban `h0/k120`).
**KAPSAM:** `tests/**` (yalnız bekleme ve komut gönderme kodu), `tests/bekle257/**`, `test/*_harness.sh`, `tests/drivers/mk/257-*.mk`, `docs/drivers/codex257*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/257-*.tsv`, üretilen haritalar.

1. Bütün sabit süreli beklemeleri say; hangisi konuk ilerlemesini ölçüyor?
2. Ortak bekleme yolunu konuk işlemci süresi ve seri/ekran ilerlemesine bağla.
3. Seri komut gönderiminde yankı karışması ve kayıp (`masa108`, `kilavuz137`).
4. Dört işlemciye 12 yük işçisiyle ve `CPUQuota=60%` altında ilgili kapıları koştur.
5. Gerçekten takılan konuk (durdurulmuş QEMU) en çok 60 saniyede kırmızı.
6. Kapı `calistir_bekle257` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C257-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex257_yamalar/`.

Kapanış: `docs/drivers/codex257_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex257_ilerleme.md`, envanter `docs/drivers/codex257_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_bekle257 calistir_masa108 calistir_arm_masa102 calistir_arm_masa103 calistir_masa135 calistir_masa139 calistir_kilavuz137 calistir_gunluk_masa127 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
