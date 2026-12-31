# CODEX GÖREVİ 215 — Kitaplık C'nin en iyisini geçsin: eşlem, sıralama, metin, sayı, JSON, regex

**1.0 ölçütü: H0 / H2**.

**Neden:** Çekirdek döngülerde C geçildi. Gerçek programın süresi kitaplıkta geçer: eşlem, sıralama, metin arama, sayı yazma ve okuma, JSON, regex. Hedef glibc ve iyi yazılmış C karşılıklarını geçmek.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex198_bulgular.md`, `codex206_bulgular.md`, `tests/lig206/`, `stdlib/README.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**KİTAPLIK İZNİ:** `stdlib/**` (`kripto/**` hariç). Genel işlevlerin adı, imzası, sonucu, hata iletisi ve panik davranışı aynı kalır. `güvensiz` ekleme. `vektor_tablo` kullanma (G616).

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `drivers/`, `test/kullanici/`, `stdlib/paralel*`, `stdlib/gruplu*` (dalga 216). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga215` dalının ilk commit'i (taban `h0/k118-onar`).
**KAPSAM:** `stdlib/**`, `test/stdlib/**`, `tests/stdlib/**`, `tests/lig215/**`, `tools/belge/sozlesme.tsv`, `belgeler/stdlib/README.md` (yalnız araçla), `test/altin/` (yalnız araçla), `tests/drivers/mk/215-*.mk`, `docs/drivers/codex215*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/215-*.tsv`, üretilen haritalar.

1. Ölçüm: her alanda en az üç boyda C karşılığı (glibc `qsort`, `memmem`, `strtod`, `snprintf`; eşlem için açık adresli iyi bir C yazımı) ile oran tablosu. C tarafı `clang -O3`, dürüst yazılmış.
2. Eşlem ve küme: düz bellek düzeni, grup yoklama (SWAR), iyi karma, büyütmede yeniden karma maliyeti. Karma saldırısına karşı bugünkü davranış zayıflamaz.
3. Sıralama: sayılar için taban sıralama/örüntü yenen hızlı sıralama, metinde önek anahtarı; kararlı/kararsız sözleşmesi aynı.
4. Metin: arama (SWAR/`vektör`), bölme, büyük/küçük harf, UTF-8 doğrulama, birleştirme; `tekrarla` ve `birlestir_liste` tek ayırmayla.
5. Sayı: tam sayı ve kesirli yazma/okuma (en kısa tam gidiş dönüş; çıktı bit bit aynı).
6. JSON ve regex: kopyasız dilim, durum tablosu; kısa satırlı dosya okuma (G651).
7. Her değişiklikte eski gövdeye karşı en az 1 milyon rastgele girdi eşliği ve uç girdiler (boş, tek öğe, hepsi eşit, tersi sıralı, NaN/-0.0, geçersiz UTF-8).

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C215-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex215_yamalar/`.

Kapanış: `docs/drivers/codex215_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex215_ilerleme.md`, envanter `docs/drivers/codex215_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_lig198 calistir_lig202 calistir_lig206 calistir_hiz180 calistir_hiz176 calistir_altin_cikti calistir_altin_sonuc calistir_belge154 calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
