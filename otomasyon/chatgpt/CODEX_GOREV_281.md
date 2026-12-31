# CODEX GÖREVİ 281 — Dosya yöneticisi: günlük işler

**1.0 ölçütü: H4**.

**Neden:** Dosya sistemi hızlandı; dosya yöneticisinde çok dosyalı işlerin doğruluğu ve iletileri bir arada sınanmadı.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex251_bulgular.md`, `docs/drivers/codex258_bulgular.md`, `docs/drivers/codex261_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

x86 masaüstü imajı sınıra yakın; 6.000 bayttan fazla büyütme. Dosya sistemi biçimi ve kurtarma kuralları değişmez.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga281` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `test/kullanici/**`, `tests/dosya281/**`, `tests/drivers/mk/281-*.mk`, `docs/drivers/codex281*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/281-*.tsv`, üretilen haritalar.

1. Kırk senaryo: çoklu seçim, kopyala, taşı, ad çakışması, iptal, geri al, çöp, arama, sıralama.
2. FAT32 ve ext2 arasında; uzun ve Türkçe adlar.
3. Yer bitince ve salt okunur ortamda ileti ve temiz geri dönüş.
4. 2.000 dosyalı dizinde açılış ve kaydırma maliyeti.
5. İlerleme gösterimi ve iptal.
6. Kapı `calistir_dosya281` (60 sn), sonuç bağımsız okuyucuyla doğrulanır.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C281-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex281_yamalar/`.

Kapanış: `docs/drivers/codex281_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex281_ilerleme.md`, envanter `docs/drivers/codex281_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_dosya281 calistir_masa261 calistir_masa254 calistir_masa248 calistir_yol166 calistir_x86_masa100 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
