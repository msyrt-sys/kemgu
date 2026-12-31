# CODEX GÖREVİ 284 — Uzun kullanımda sabit bellek ve hız

**1.0 ölçütü: H5**.

**Neden:** Kullanıcı sistemi günlerce açık bırakır. Bir iş günü hızlandırılmış olarak hiç ölçülmedi.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex248_bulgular.md`, `docs/drivers/codex254_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Tek QEMU, koşu başına en çok 20 dakika. Çekirdek bellek ayırıcısını değiştirme; orada bulgu çıkarsa kaydet.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `runtime/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga284` dalının ilk commit'i (taban `h0/k121`).
**KAPSAM:** `test/kullanici/**`, `drivers/**` (kripto hariç), `tests/uzun284/**`, `tests/drivers/mk/284-*.mk`, `docs/drivers/codex284*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/284-*.tsv`, üretilen haritalar.

1. Hızlandırılmış iş günü: 300 uygulama aç/kapa, 100 dosya işi, 100 sayfa, 50 indirme, 1.000 komut.
2. Her yüzde birde bellek, süreç, açık dosya, soket ve pencere sayısı.
3. Artan her değerin nedeni; düzelt.
4. Son saatin tuş gecikmesi ilk saatinkiyle aynı mı.
5. İki mimari.
6. Kapı `calistir_uzun284` (60 sn): kısa tur, artış sıfır.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C284-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex284_yamalar/`.

Kapanış: `docs/drivers/codex284_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex284_ilerleme.md`, envanter `docs/drivers/codex284_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_uzun284 calistir_masa248 calistir_masa254 calistir_hiz176 calistir_x86_masa100 calistir_kem_os_arm calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
