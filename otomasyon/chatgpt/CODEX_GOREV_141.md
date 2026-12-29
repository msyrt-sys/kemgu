# CODEX GÖREVİ 141 — Masaüstü: kaybolan tuşlar ve ilk günün yedi eksiği

**1.0 ölçütü: H6 (masaüstü)** (`belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** (1) HP G6'da öykünmeyle koşan ARM64 masaüstüne test `calistir /ev/bin/yuk.elf` yazdı, ekrana `calistir /ev/bin/yuke` geldi: masaüstü çizimle meşgulken üç tuş kayboldu ve `calistir_arm_masa103` (`izle`) kırmızı. Aynı test Spark'ta geçiyor, yani kayıp konuğun hızına bağlı; yavaş ya da yüklü gerçek bilgisayarda kullanıcının yazdığı da kaybolur. (2) Dalga 137 kılavuzu yazarken yedi masaüstü eksiği buldu (`otomasyon/chatgpt/codex137_bulgular.md`, C137-001…007).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her madde bitince commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `tohum/`, `runtime/kdl_runtime*.c`, `runtime/kem_heap.kem`, `runtime/kem_tahliye.kem`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, Makefile'daki `TAHLIYELI` listesi (dalga 140'ta). Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga141` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek diske yazma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma.
**KAPSAM:** `test/kullanici/masaustu.kem` ve masaüstü uygulamaları, `drivers/girdi/**`, `drivers/ekran/**`, çekirdeğin girdi olay yolu (`runtime/mimari/*/` içinde yalnız girdi kuyruğu, gerekçesi ölçülmüş), `tests/qemu/*141*` ve masaüstü kâhinleri, `tests/drivers/masa141/**`, `tests/drivers/mk/141-masa.mk`, `test/kapi_haritasi.d/141-masa.tsv`, `belgeler/kullanici/**` ve `belgeler/KEMGU_OS_*.md` (değişen davranış), `docs/drivers/codex141*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Kaybolan tuşlar (önce bu)
1. Tuşun yolunu çıkar: aygıt kuyruğu → çekirdek olay halkası → masaüstü olay döngüsü → uygulama. Her durakta gelen/giden/atılan sayacı. Kaybı Spark'ta kesin biçimde üret: `KEMGU_HIZLANDIRICI=tcg` ve masaüstünü bilerek yavaşlatan bir çizim yükü; tek seferde 20, 200 ve 2000 tuş; ARM64 (virtio) ve x86_64 (PS/2, USB HID, virtio).
2. Kaybın olduğu yeri onar: basış ve bırakış olayları hiç atılmaz, fare hareketi birleştirilebilir; halka dolarsa aygıt bekletilir ya da halka büyür; kaybolan olay kalırsa sayılır ve izleyicide görünür. Basılı kalan tuş (bırakışı kaybolan) olmamalı. Süre sınırını uzatmak onarım değildir.
## B. Yedi eksik
3. C137-001: kaydederken klasör seçimi (Dosyalar görünümünden). C137-004: dosyayı Ctrl+C / Ctrl+V ile kopyalama, F5'in çakışma denetimiyle. C137-003: menüdeki "Kapat" → "Masaüstünden çık"; güç menüsüne "Bilgisayarı kapat" ve kayıtsız belge onayı.
4. C137-002: tarih ve saat satırı (yalnız yönetici). C137-006: giriş ekranında klavye düzeni ve büyük harf durumu, "yöneticine başvur" iletisi. C137-007: ağ sayfasında "kablolu; Wi-Fi yok". C137-005: olay döngüsü 5 saniyedir yanıt vermeyen pencerede "yanıt vermiyor" etiketi.
5. Her değişiklik klavye ve fareyle, dört çözünürlükte, %100 ve %200 ölçekte; dalga 139'un ortak düğme, seçim ve ileti bileşenleriyle. Kılavuzun ilgili sayfası ve 139'un denetimi birlikte güncellenir.
## C. Teslim
6. `calistir_masa141`: tuş sayacı eşitliği (2000 tuş, iki mimari, yavaşlatılmış konuk) ve yedi eksiğin senaryoları. En az on iki sabotaj. `calistir_arm_masa103` zorla öykünmeyle üç kez üst üste yeşil.
7. `codex141_ilerleme.md`, `codex141_bulgular.md` (en üstte üç cümle), en çok 20 PNG. 100, 117, 120, 127, 135, 139 masaüstü kapıları iki mimaride, `calistir_kilavuz137 calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler calistir_belge_baglari lint` yeşil (`git fetch` yapma).
