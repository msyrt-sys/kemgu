# CODEX GÖREVİ 225 — Gerçek işlerde C'yi geç: 217'nin on bir bulgusu

**1.0 ölçütü: H0**.

**Neden:** Dalga 217: 34 sıradan işin 21'inde C'nin gerisindeyiz (seyrek matris 2,61×, metin farkı 2,58×, FFT 1,59×). Elle düzeltilmiş IR ile 2,12 / 2,54 / 1,54 kat kazanç gösterildi. Şimdi bunlar derleyicinin genel kuralı olacak.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ". Önce `docs/drivers/codex217_bulgular.md`, `docs/drivers/codex217_yamalar/README.md`, `tests/lig217/`, `tests/lig680/` ve LOOP.md içinde yalnız D-1580…D-1716 satırları (`grep -n "D-16\|D-17"`).
Bu koşum **insansızdır** ve UZUNDUR: soru sorma, durma. Her mantıksal birimde commit at. Kalemler bitince ek havuza geç.

**DERLEYİCİ İZNİ (kullanıcı onayı 28.12):** `selfhost/codegen.kem` değişebilir. Sınırları:
- Yalnız üretilen IR. Hiçbir programın kabulü, tanısı, sonucu, panik iletisi, panik sırası ve panikten önceki yan etkisi değişmez.
- Sınır denetimi kaldırılmaz; kapı yöntemiyle döngü dışında bir kez, 64 bitte sorulur. Kapı tutmazsa denetimli yol koşar.
- 32 bit sarma ayrıca sorulur: koşul, sınır, sayaç ve indis ifadesi 32 bitte sarabilir. Bir adın değişmediğini varsayıyorsan atama, `&`, `&değişken`, yöntem alıcısı (`s.artir()`), kapanış, küresel, `güvensiz`/asm ve takma ad (aynı dizinin iki adı) yollarının HEPSİNİ say. Daha önce iki sessiz yanlış sonuç böyle çıktı.
- Dizi başlığı ya da veri adresi, büyüme ve tahliye üzerinden taşınamaz. Tip, sahiplik, bölge, tahliye, görev ve `sabitsüre` kurallarına dokunma; `-none` hedefinin çıktısı aynı.
- Kesirli toplamada sıra değişmez, `fma` yok; `nsw`/`nuw` yalnız kapıda kanıtlanmışsa.
- Eski tohumla kurulmalı; iki kuşak aynı çıktı.

**DOKUNMA:** `src/`, `runtime/kdl_*`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `tohum/`, `test/check_korpus`, `test/moduller`, `stdlib/kripto/**`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `.github/`, `tools/kabul/`, `stdlib/`, `drivers/`, `test/kullanici/`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline=''). Birleştirme, rebase, push ve PR YOK. Ağdan bir şey indirme. G6'ya ve 10.57.0.0/24'e bağlanma, dış ağa çıkma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda tek QEMU; tam, geniş ve dayanıklılık takımı yok. Elle koşturduğun üretilmiş programı `/home/msyrt/sinirli.sh <komut>` ile çalıştır (bellek tavanı). Ölçüm sırasında makine yüklüdür: komut sayısı ya da `taskset` ile en az süre kullan, %3 altı farkı kazanç sayma.
**DALGA TABANI:** `codex/dalga225` dalının ilk commit'i (taban `h0/k119-onar`).
**KAPSAM:** `selfhost/codegen.kem`, `test/cg_korpus/cg_lig225.kem`, `tests/lig225/**`, `tests/lig680/**` (yeni biçim ve bozma), `tests/lig217/**` (yalnız tavan), `test/altin/` (yalnız araçla), `tests/drivers/mk/225-*.mk`, `docs/drivers/codex225*`, `docs/drivers/codex158_envanter.tsv` (yalnız aracıyla), `otomasyon/chatgpt/**`, `test/kapi_haritasi.d/225-*.tsv`, üretilen haritalar.

1. Tabanı yeniden ölç: `tests/lig217` 34 iş (taban derleyici 217'den yeni kurallar içeriyor; kapanmış olanları düş).
2. C217-001 (birikimli satır, taşmama), C217-002 (dolaylı indisin toplu denetimi), C217-003 (çift adres aralığı): genel kural olarak.
3. C217-004, 005, 008, 007, 006, 011, 009, 010: kazanca göre sırayla. Tavanı %5 altındaysa yazma, kaydet.
4. Her kural için: `uretec.py`ye düşman biçim (32 bit uçları, takma ad, yöntem alıcısı, kapanış, başvuru, panik ortada), kapının HER koşulu için `boz.py` bozması; hepsi kırmızı olmalı.
5. Eski 15 program (`tests/lig198`) gerilemez. Sonra 34 iş tablosu: hedef en az 28 işte C'nin önünde ya da %3 içinde.
6. Geride kalan işlerde ikinci kök neden turu.

**Kural:** ölçülebilir kazancı olmayan değişiklik kalmaz, sonucu yazılır. Her yeni kural/kapı için onu kırmızıya çeviren bir bozma. Yalnız kıyas programını hızlandıran özel desen yasak.
**Ek havuz:** ölçümde en geride kalan üç kalemle ikinci tur; sonra üçüncü tur.

Bulgu olursa C225-NNN, en küçük örnek ve yama önerisi `docs/drivers/codex225_yamalar/`.

Kapanış: `docs/drivers/codex225_bulgular.md` (önce, sonra, kalanlar; en üstte beş satır özet), `otomasyon/chatgpt/codex225_ilerleme.md`, envanter `docs/drivers/codex225_belgeler.tsv`. Harita `.tsv` satırı yazdığın dosyaları commit'ledikten SONRA denetle. Yeşil: `calistir_codegen_bootstrap calistir_altin_cikti calistir_altin_sonuc calistir_esdeger calistir_lig198 calistir_lig202 calistir_lig206 calistir_lig211 calistir_lig217 calistir_lig680 calistir_dizi_sinir_test calistir_asan_matris calistir_bayt_gorunum calistir_vektor205 calistir_perf_bellek calistir_tahliye_dongu calistir_sabotaj158 calistir_kapi_kayit calistir_kapi178 calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir lint` (adı olmayan kapıyı yaz ve geç; `git fetch` yapma).
