# CODEX GÖREVİ 52 — Masaüstü hedefi 15. adım: KEMGU-OS içinde KEMGU araçları, yedekleme, kabuk betikleri

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef bir x86_64
UEFI mini PC'de (Lenovo ThinkCentre M900 Tiny) günlük kullanılabilir masaüstü. Dalga 51 ağdan güncellemeyi, geri dönüşlü
çekirdek yuvalarını, boşta güç tasarrufunu ve çok çekirdekli masaüstünü kurdu. Bu dalga: (1) dilin öz-barındırma hedefinin
işletim sistemi ayağı — KEMGU'nun kendi sözcük çözümleyicisi/ayrıştırıcısı/denetleyicisi KEMGU-OS içinde bir kullanıcı
programı olarak, (2) kullanıcı verisinin yedeklenmesi, (3) kabuk betikleri. **Önce var olanı ölç:** `test/kullanici/`
altında 70'ten fazla kullanıcı programı ve onları ELF'e çeviren hedefler var (`tests/qemu/surec_elf.py`); kabukta boru ve
iş denetimi var. Bir bölüme başlamadan önce mevcut kodu bul, ne yaptığını ölç, üstüne kur — yeniden yazma.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-51 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex52_bulgular.md`'ye **C52-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex52_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-51 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex52_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga52_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga52`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. KEMGU-OS içinde KEMGU araçları — ÖNCE BU
Not: `selfhost/` ve derleyici KAPSAM DIŞIDIR, değiştirilmez. Bu bölüm onları OLDUĞU GİBİ kullanıcı ELF'i olarak derler;
eksik kalan yerleşikler kullanıcı alanı çalışma zamanına (`runtime/*.kem`, `test/kullanici/**`) eklenir.
1. **Fizibilite ölçümü:** `selfhost/lexer.kem` (ya da self-host derleyicinin `--token` yolu) kullanıcı ELF'i olarak
   derlenebiliyor mu? Eksik yerleşikleri (dosya okuma, metin, dizi, çıktı) listele; her biri için kullanıcı alanı
   karşılığının var olup olmadığını ölç. Sonuç tablosu `docs/drivers/dalga52_oz_barindirma.md`.
2. **`kemgu --token` konuk içinde:** eksikleri kullanıcı alanında tamamla; konuktaki `/ev/ornek.kem` için `--token`
   çıktısı, aynı dosyanın konakta `build/codegen --token` çıktısıyla BAYT BAYT aynı olmalı (iki derleyiciyle kurulmuş
   iki ELF). Türkçe tanımlayıcılı bir dosya da içinde.
3. **`--parse` ve `--check` konuk içinde:** aynı yöntemle ilerle; ulaşılan en ileri aşamayı (token / parse / check)
   ve her aşamada bellek tepe değeri, süreyi kaydet. Bellek yetmezse sınırı ölç ve yaz (tavan yükseltme değil, ölçüm).
4. **Düzenleyici bütünleşmesi:** Dalga 48 düzenleyicisinde `.kem` dosyası için "Denetle" (F7): konuk içindeki
   denetleyiciyi çalıştırır, tanıları satır/sütunla listeler, tıklayınca satıra gider. Ulaşılan aşama `--check`
   değilse yalnız ulaşılan aşamanın hataları (ör. sözdizimi) gösterilir ve bu kılavuzda açıkça yazılır.

## B. Yedekleme
5. Yedekleme aracı: `/ev`'in (seçilen dizinlerin) USB depolamaya ZIP olarak yedeklenmesi, artımlı mod (yalnız
   değişenler, değişiklik zamanı + boyut + SHA-256 ile), yedek listesi ve geri yükleme (seçili dosyalar ya da tümü).
   Konakta Python `zipfile` ile bayt düzeyinde doğrulama. Yedek sırasında güç kesintisi (Dalga 49 yöntemi) yarım bir
   yedeği "tam" saymamalı.
6. Zamanlanmış yedek (RTC'ye göre günlük/haftalık) ve masaüstü bildirimi; hedef USB takılı değilse sonraki takılışta.

## C. Kabuk betikleri
7. Mevcut kabuğu ölç; betik dosyaları (`.kbs` ya da var olan uzantı): değişkenler, `eğer/değilse`, `iken`, `için`
   (dosya listesi üzerinde), işlevler, çıkış kodu, boru ve yönlendirmeyle birlikte. Türkçe anahtar kelimeler kabuğun
   mevcut diliyle tutarlı.
8. Açılışta kullanıcı betiği (`/ev/<ad>/.baslangic`) ve betikten masaüstü bildirimi gönderme.
9. Betik hata ayıklama: satır izleme kipi ve hata satırı numarası.

## D. Günlük kullanım cilası
10. Masaüstü arama (Super): uygulamalar, ayarlar ve dosyalar tek kutudan.
11. Son kullanılan dosyalar listesi (dosya yöneticisi ve düzenleyici).
12. Ekran görüntüsü aracının (Dalga 45) çıktısını panoya kopyalama.

## E. Teslim
13. ARM64 paritesi: kullanıcı ELF'i olarak `--token` ARM64 QEMU'da da (uygulanabiliyorsa).
14. Kılavuz: konukta KEMGU araçları, yedekleme, betikler.
15. Performans: konukta `--token`/`--parse` süreleri ile konaktaki süreler tablosu.
16. Dalga 51'den kalan açık bulgular (`codex51_bulgular.md`). Ayrıca: `tests/qemu/dalga51_bos.py` boşta HLT kapısı yalnız `n*2>=ornekler` (%50) istiyor, ölçülen ~%98 — eşiği yük altındaki ölçümle gerekçelendirerek sıkılaştır (PR #475 incelemesi).
17. İki ardışık yeşil tam takım; `codex52_ilerleme.md`, `codex52_bulgular.md`; draft PR.

## Ek havuz
1. Konuk içinde basit `.kem` örnekleri klasörü ve "Yeni KEMGU dosyası" şablonu.
2. Yedekleri sıkıştırma oranı ve süre raporu.
3. Kabukta sekme tamamlama betik işlevleri için.
