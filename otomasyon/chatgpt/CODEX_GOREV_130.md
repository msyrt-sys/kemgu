# CODEX GÖREVİ 130 — Modül yükleyicinin hızı

**1.0 ölçütü: H0 (derleme hızı)** (`belgeler/KEMGU_1.0_Hedefi.md`). Ölçüte bağlanamayan fikir `codex130_bulgular.md`de "1.0 sonrası" başlığına yazılır.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Bir madde 90 dakikada bitmezse o anki sonucu yaz, sonrakine geç. Her madde bitince commit at.

**KAYNAK:** `docs/drivers/codex126/MODUL.md`, `OLCUM.md`, B126 yamaları.
**BİÇİM:** depodaki `selfhost/`, `stdlib/`, `tohum/`, `runtime/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md` DEĞİŞMEZ. Çıktı `docs/drivers/codex130/` altında sıralı yamalar (`P130_NN.patch/.md`). Deneme izlenmeyen kopyada (`build/oneri/`). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga130` dalının ilk commit'i. Birleştirme ve rebase YOK, **push ve PR YOK**. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA.
**MAKİNE PAYLAŞIMLI:** `make` en çok -j2, QEMU yok, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Her deneme `systemd-run --user --scope -p MemoryMax=2G` ile koşar.
**KAPSAM:** `docs/drivers/codex130*`, `test/modulhiz130/**`, `tools/derleme/*130*`, `tests/drivers/mk/130-modul.mk`, `test/kapi_haritasi.d/130-modul.tsv`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Ölçüm
1. Aileler: zincir (N dosya art arda), yelpaze (bir dosya N modül alır), dallanan (her katta iki dosya, sonra birleşir), yıldızlı yeniden yayım, aynı küçük modülü alan N dosya, ortak büyük modül. N = 25/50/100/200/400. Her biri için dosya okuma, sözcükleme, ayrıştırma, imza taşıma sayıları ve CPU/tepe bellek. Hangi aile doğrusaldan hızlı büyüyor?
2. Gerçek kaynaklar: `stdlib` kullanan en büyük beş program, `test/ornekler/gunluk122`, sürücü testleri: toplam sürenin ne kadarı yükleyicide?
## B. Yamalar
3. Bir dosya bir derlemede bir kez okunur, bir kez sözcüklenir, bir kez ayrıştırılır. Sonuç, o dosyayı alan her modülün gözünden aynı kalmalı: görünen adlar, tanıların dosyası ve konumu, tanı SIRASI, göreli yollar, iki dosyada aynı adlı tipler.
4. İmza taşımadaki karesel iş: aynı modülün imzaları her alıcı için yeniden taşınmasın.
5. B126'nın kabuk denetimindeki CPU gerilemesini gider. 41 dönüşümlü çiftte kabuk ve stdlib programları yavaşlıyorsa o yamayı verme, ölçümü yaz.
## C. Doğrulama ve teslim
6. Her yama ayrı ayrı ve hepsi birlikte: izlenen `.kem`lerde `--checkdump`, `--llvm` ve `--arayuz-dizini` kipi tabanla birebir aynı; tek dosya değişince artımlı derleme doğru; iki kuşak IR aynı; ASan temiz.
7. `calistir_modulhiz130`: ailelerin sayaçla (süreyle değil) doğrusal kaldığını denetler; 60 saniyeden kısa; en az altı bozma kırmızı.
8. `docs/drivers/codex130/SIRA.md`, `codex130_ilerleme.md`, `codex130_bulgular.md` (en üstte üç cümle). `calistir_kapi_kayit calistir_kapi_kapsam calistir_belge_baglari lint` yeşil.
