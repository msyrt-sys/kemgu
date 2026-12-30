# CODEX GÖREVİ 234 — Gerçek programlar: on örnek proje

**1.0 ölçütü: H2 / H6**.

**Neden:** Dilin eksikleri ve kullanım zorluğu ancak gerçek programda görünür. Bugünkü örneklerin çoğu tek konulu.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `belgeler/` içindeki kitap ve kılavuz başlıkları, `stdlib/README.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

Programlar açık, yorumlu ve öğretici olsun. Dilde bulduğun her engeli küçük örnekle bulgu yaz; derleyiciyi değiştirme.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga234` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `ornekler/**` (yeni), `tests/ornek234/**`, `belgeler/ornekler/**` (yeni), `tests/drivers/mk/234-*.mk`, `docs/drivers/codex234*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/234-*.tsv`, üretilen haritalar.

1. Metin arama aracı (grep benzeri), JSON biçimleyici, CSV çözümleyici ve özetleyici.
2. Yerel döngüde çalışan küçük HTTP sunucusu ve istemcisi (yalnız 127.0.0.1).
3. Günlüklü anahtar-değer deposu; metin sıkıştırma aracı.
4. Küçük yorumlayıcı (ifade dili), satranç hamle üreteci, ışın izleyici, birim dönüştürücü.
5. Her proje: birim sınaması, bağımsız kâhinle eşlik, aynı işi yapan C ya da Python ile süre ve satır kıyası.
6. Bulgu listesi: dilde ne zorladı, hangi iletiler anlaşılmadı, hangi kitaplık eksikti. Kapı `calistir_ornek234` (60 sn).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C234-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex234_yamalar/`.

Kapanış: `docs/drivers/codex234_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex234_ilerleme.md`, envanter `docs/drivers/codex234_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_ornek234 calistir_kapi_kayit calistir_uretilenler calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
