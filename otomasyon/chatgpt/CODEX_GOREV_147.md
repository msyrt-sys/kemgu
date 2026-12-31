# CODEX GÖREVİ 147 — Tam takım yarı sürede bitsin

**1.0 ölçütü: H0–H8'in hepsi** (her birleştirme bu takımı bekliyor; `belgeler/KEMGU_1.0_Hedefi.md`).

**Neden:** HP G6'da tam takımın ilk 1200 kaydı 7,5 saatlik iş. Yarısı 39 kapıda. En pahalıları aynı şeyi yapıyor: `test/bm_x86_surec_harness.sh` her koşumda `test/kullanici/*.kem` altındaki **bütün** kullanıcı programlarını yeniden derliyor (G6'da 4–5 dakika), oysa kaynak, derleyici ve bayraklar aynı. Çekirdek için içerik adresli önbellek zaten var (`test/cekirdek_onbellek.sh`), kullanıcı programları için yok ya da bu yolda kullanılmıyor.

Ölçülen süreler (G6, sn, 8 iş): kurulum_komutlari 668, duzenle 456, boru 451, v1_kesinti 444, kabuk_tahliye 443, ekran_fare_bolum_usb 427, dosyalar_bolum_gezgin 425, cok_surec_arka 401, kabuk14_6 397, kabuk14_1 390, surec 362, cok_surec_* 350'ler, v1_tam_* 350'ler, kaynak_editor_* 340'lar, kaynak_cocuk_* 330'lar (hepsi `calistir_bm_x86_…`).

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5). `CLAUDE.md` kalıcı dersler ve "ÖLÇÜM ARACI KONTROL LİSTESİ".
Bu koşum **insansızdır**: soru sorma, durma. Her mantıksal birimde commit at.

**DOKUNMA:** `src/`, `selfhost/`, `stdlib/`, `runtime/`, `tohum/`, `drivers/`, `test/check_korpus`, `test/cg_korpus`, `test/moduller`, `test/kullanici/**`, `belgeler/dil/`, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`. Türkçe dosyada `sed -i`/`awk` yok; python (utf-8, newline='').
**DALGA TABANI:** `codex/dalga147` dalının ilk commit'i. Birleştirme, rebase, push ve PR YOK. G6'ya, AMT'ye, 10.57.0.0/24'e BAĞLANMA. Gerçek diske yazma.
**MAKİNE PAYLAŞIMLI ve ısınıyor:** `make` en çok -j2, aynı anda en çok 1 QEMU, tam takım yok, `MemAvailable` 10 GB altındaysa derleme başlatma. Dalga 145 (örnek programlar) ve 146 (masaüstü kâhinleri: `tests/qemu/*kahin*` içindeki beklenti ve renkler) aynı anda çalışıyor; onların alanına girme.
**KAPSAM:** `test/*onbellek*`, `test/bm_x86_*_harness.sh`, `tests/qemu/surec_elf.py`, `tests/qemu/surec_imaj.py`, `tools/kosucu/**`, `tools/kapi/**`, Makefile ve `mk` tarifleri (yalnız süre için), `docs/drivers/codex147*`, `otomasyon/chatgpt/**`, üretilen haritalar.

## A. Ölç
1. Bir pahalı kapıyı (`calistir_bm_x86_boru`) adımlara böl: kullanıcı programı derlemesi, çekirdek derlemesi, imaj, QEMU açılışı, deney. Tablo yaz. Varsayım değil ölçüm: derleme beklenen kadar yer tutmuyorsa asıl payı alan adımı hedefle.
## B. Kısalt
2. Kullanıcı ELF'lerine çekirdeğinki gibi içerik adresli önbellek. Anahtar: birleşik kaynak ve bütün bağımlılıklarının özeti, derleyici ikilisinin özeti, bayraklar, bağlayıcı betiği, clang ve lld sürümü. Aynı anda koşan işler güvenli olsun: geçici ada yaz, atomik adla, yarım kayıt asla okunmasın.
3. Her kapı bütün programları istemiyor. Kâhinin gerçekten imaja koyduğu programlardan fazlasını derleme.
4. Aynı açılışı tekrar tekrar yapan kapılarda (`cok_surec_*`, `v1_tam_*`, `kaynak_*`, `kabuk14_*`) hazırlık payı ne? Ortak hazırlığı make hedefi olarak bir kez yaptır. **Deneylerin kendisini, tur sayısını, süre sınırlarını ve iddiaları azaltma.**
5. Disk: önbelleğe boyut sınırı ve eskiyi temizleme, çekirdek önbelleğinin kuralıyla aynı.
## C. Kanıt
6. Önbellekli ve önbelleksiz ELF bayt bayt aynı. Sabotajlar: kaynak, bağımlı modül, derleyici, bayrak, bağlayıcı betiği değişince ıskalama; bozuk ya da yarım kayıt kullanılmıyor; önbellek kapalıyken eski davranış.
7. Önce/sonra: en az altı pahalı kapı tek başına ve bütün takım için hesap (kapı süreleri tablosundan).
## D. Teslim
8. `codex147_ilerleme.md`, yeni hedef `calistir_kullanici_onbellek147`, `calistir_kapi_kayit calistir_kapi_kapsam calistir_uretilenler calistir_kapi_butcesi lint` yeşil (`git fetch` yapma).
