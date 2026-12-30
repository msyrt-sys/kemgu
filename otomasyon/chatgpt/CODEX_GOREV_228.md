# CODEX GÖREVİ 228 — Hesap kitaplığı: matris, FFT, görüntü, ses, büyük sayı

**1.0 ölçütü: H0 / H2**.

**Neden:** Hızlı bir dilin değeri, hazır hızlı kitaplıkla görünür. Matris, FFT, görüntü ve büyük sayı işlerinde kullanıcı bugün kendi döngüsünü yazmak zorunda.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `stdlib/matris.kem`, `stdlib/paralel.kem`, `stdlib/README.md`, `docs/drivers/codex217_bulgular.md` (FFT, seyrek, bulanık, sobel satırları), `docs/drivers/codex226_bulgular.md`.
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**KİTAPLIK İZNİ:** yalnız YENİ dosyalar `stdlib/fft.kem`, `stdlib/goruntu.kem`, `stdlib/ses.kem`, `stdlib/buyuk_sayi.kem`, `stdlib/seyrek.kem` ve var olan `stdlib/matris.kem`. `güvensiz` yok. Genel adlar Türkçe, hata `sonuç` ile döner.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `selfhost/`, `drivers/`, `test/kullanici/`, öteki `stdlib/` dosyaları. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga228` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** yukarıdaki kitaplık dosyaları, `test/stdlib/**` (yeni), `tests/hesap228/**`, `tools/belge/sozlesme.tsv`, `belgeler/stdlib/**` (araçla), `test/altin/` (yalnız araçla), `tests/drivers/mk/228-*.mk`, `docs/drivers/codex228*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/228-*.tsv`, üretilen haritalar.

1. Matris: blok çarpım (önbellek boyuna göre), LU, Cholesky, çözme; tek çekirdek ve `paralel` ile. Kıyas: iyi yazılmış C ve varsa kurulu BLAS.
2. FFT: gerçek ve karmaşık, 2 kuvvetleri ve Bluestein; doğruluk sınırı yazılı.
3. Görüntü: bulanıklaştırma, Sobel, ölçekleme, renk dönüşümü; ses: karıştırma, süzgeç, örnekleme dönüşümü.
4. Büyük tamsayı: toplama, çarpma (Karatsuba), bölme, ondalık dönüşüm. Kriptografi için OLMADIĞI yazılı.
5. Seyrek matris (CSR) ve çarpımı.
6. Her işlev: bağımsız kâhinle (Python) rastgele eşlik, uç girdiler, kıyas tablosu, belge örneği.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C228-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex228_yamalar/`.

Kapanış: `docs/drivers/codex228_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex228_ilerleme.md`, envanter `docs/drivers/codex228_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_hesap228 calistir_belge154 calistir_altin_cikti calistir_altin_sonuc calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
