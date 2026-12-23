# CODEX GÖREVİ 77 — H8: kurulum kılavuzu, dil kitabı ve sürüm notları (her örneği derlenip koşulan belgeler)

**1.0 ölçütü: H8** (`belgeler/KEMGU_1.0_Hedefi.md`, D-984). Ölçüte bağlanamayan fikir `codex77_bulgular.md`'de "1.0 sonrası"
başlığına yazılır, UYGULANMAZ.

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı). `CLAUDE.md` kalıcı dersler:
"rc=0 bir İDDİADIR", "Beklenmedik sonuç önce ARACI şüpheli kılar".

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 75 dakikada ilerlemezse `codex77_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** Bu dal dalga 76 dalının (`e687edbd5798ca450e8ebfddd75b4840b892c7ba`) üstünde başlar; dalga 75 (#511) ve 76'nın (#513) PR'ları henüz main'e
girmemiş olabilir. **Dalga 78 AYNI ANDA ayrı bir oturumda koşuyor.** Tam takımlar Spark'ta kilitle sıraya girer (bekleme
normaldir; `~/kemgu-bin/make` kilidi KENDİSİ alır, dışına ikinci `flock` SARMA). Makinede başka işler de koşuyor: süre ölçen
kapılar yük altında kırmızı verebilir; eşiği DEĞİŞTİRME, tek başına yeniden koş ve sonucu yaz. Teslimden önce
`git merge origin/main`; rebase YOK.

**Belge kuralı:** Belge bir İDDİADIR. Kitaptaki her KEMGU örneği iki derleyiciyle (`build/kemgu`, `build/codegen`) derlenir, koşulur
ve belgede yazan çıktıyla karşılaştırılır. "Bu kod reddedilir" diyen her örnekte beklenen tanı kodu iki derleyicide de çıkmalıdır.
Çalışmayan örnek belgeye GİRMEZ; dilin söz verdiği ama çalışmayan şey bulguysa **C77-xxx** olarak yazılır (en küçük örnek + iki
derleyicinin çıktısı). Belgeye gömülü test sayısı, süre ve "bugün şu kadar" cümlesi yazma (ertesi gün bayatlar).

**Dil:** Türkçe, sade, kısa cümle. Okur: programlama bilen ama KEMGU'yu hiç görmemiş biri. Övgü ve pazarlama dili yok. Bir özellik
tasarlanmış ama yoksa "henüz yok" diye yaz (ör. arka plan tahliyesi D-780, vektör karşılaştırma üretimi).

**DOKUNMA:** dalga 78'in dosyaları (`tools/g6/**`, `tests/qemu/cpu_cekisme.py`, `tests/drivers/mk/78-*`,
`test/kapi_haritasi.d/78-*`), `test/ornekler/kem_os_x86_*.kem`, `test/kullanici/masaustu.kem`, `runtime/**`, `drivers/**`.
`CLAUDE.md` dil özetini DEĞİŞTİRME; yanlış bulduğun satırı bulgulara yaz. `belgeler/KEMGU_1.0_Hedefi.md` yalnız Claude'undur.
**G6'ya, AMT'ye ve 10.57.0.0/24 ağına ERİŞME. İNDİRME YOK.**

**KAPSAM:** `test/ornekler/*.kem`, `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`, `test/kullanici/**`, `tools/**`,
`belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`, `test/kapi_haritasi.d/**`, `test/olcum/kapi_disarida.tsv`.
**Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-75 aynı kapsamla
yürüdü). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex77_bulgular.md`'ye **C77-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine,
root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.**
`calistir_derleme_olcum` tavanlarını YÜKSELTME. SSH anahtar/kimlik işlerine ve SSH kimliği üreten eski sürücü hedeflerine (Intel
e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümünü oturuma yapıştırma; `build/` altına
yaz, yalnız özetini kullan.

## Çalışma biçimi
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (kendi kodumuzda geçici bir hata → kendi testimiz kırmızı) + ayrı
  commit + `docs/drivers/codex77_ilerleme.md` notu. Mutasyonun gerçekten uygulandığını `grep -c` ile say. POZİTİF şekil de olsun.
- **Bölümler arası SEÇİCİ doğrulama:** `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları.
  Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA; dosyayı `test/kapi_haritasi.d/77-*.tsv`'ye ekle.
- **TAM TAKIM YALNIZ BİR KEZ:** teslimden önce, `git merge origin/main` sonrasında (`## Son tam takım`). Kırmızıdan sonra kapıları
  tek başına düzelt; ikinci takım koşma (ikinci onay takımını entegrasyon betiği koşar). Takımdan önce `build/*.??????`,
  `build/kemgu-py.*`, `build/surec.*`, `build/nic.*`, `build/nic_gunluk.*` ve `__pycache__` temizlenir.
- **Yeni kapı KÖK `test_tumu`'ya bağlanmalı** (`tests/drivers/mk/77-*.mk` + kök `Makefile`'da `include`; örnek 76-masaustu.mk).
  Doğrula: `make calistir_kapi_kayit`. QEMU kapısına `tools/kosucu/bellek.tsv` satırı ekle. Yeni kapıların toplam süresi ≤ 4 dk.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga77`. Dal adını değiştirme, yeni dal açma, rebase,
  auto-merge, ready YOK.

## A. Örnek denetleyicisi (önce araç)
1. **`tools/belge/ornek_denetle.py`:** Markdown içindeki ` ```kemgu ` bloklarını bulur. Blok üstündeki açıklama satırı türünü verir:
   `<!-- kos cikis=0 -->` + ardından ` ```cikti ` bloğu · `<!-- ret T001 -->` · `<!-- parca -->` (derlenmez; gerekçesi zorunlu).
   Etiketsiz blok KIRMIZI. İki derleyici de aynı sonucu vermeli. Birim testi: yanlış çıktı, yanlış tanı kodu, etiketsiz blok,
   gerekçesiz `parca` ve hiç blok bulunmayan dosya ayrı ayrı kırmızı.
2. **Kapı `calistir_kitap`:** kitabın ve kurulum kılavuzunun bütün örnekleri. `parca` oranı %10'u aşarsa kırmızı.

## B. Dil kitabı (`belgeler/kitap/`, bölüm başına bir dosya)
3. Başlangıç: ilk program, derleme ve çalıştırma, değişkenler, temel tipler, sayı taşması ve dönüşüm (`olarak`).
4. Denetim akışı: `eğer`, `iken`, `için`, `eşleş` (kapsayıcılık M001), işlevler, kapanışlar.
5. Veri: yapı, çeşit, dizi, metin (KEMGU dizgisinde kaçış YOK, D-400), `seçimlik` ve `sonuç` (null ve exception yok).
6. Bellek: bölgeler, `&` ve `&değişken`, `güvensiz` ve ham işaretçi, dizi sınırı paniği. Okur "neden çöp toplayıcı yok, neden free
   yazmıyorum" sorusunun yanıtını örneklerle görmeli.
7. Tek kullanımlık değerler: `tekkez`, `kullan`, `imha`, `yapı tekkez`, sık yapılan üç hata ve tanıları (L001, L002, L005).
8. Generic, `özellik`/`uygula`, bound'lar; modüller, `genel`, seçili ve glob içe aktarma, takma ad.
9. Eşzamanlılık: `görev`, `kanal`, taşıma kuralı ve reddedilen veri yarışı örneği. Sabit süre ve `yetki` için kısa giriş bölümü.
10. Ek: tanı kodları dizini. Kaynaklardan ÜRETİLİR (`tools/belge/tani_dizini.py`): kod, C iletisi, kitapta geçtiği yer. Üretilen
    dosya bayatsa kapı kırmızı (`uretilenler` düzenine bağla). İletiler `src/*.c`'den okunur, `src/` DEĞİŞTİRİLMEZ.

## C. Kurulum kılavuzu
11. **`belgeler/KURULUM.md`:** Linux ARM64, Linux x86_64 ve Windows'ta gereken paketler, derleme, tek kapı ve tam takım. Paket listesi
    `.github/workflows/ci.yml` ve `CLAUDE.md` ile tutarlı mı diye denetleyen küçük kapı (fark varsa hangisinin eksik olduğunu basar).
12. **KEMGU-OS'u denemek:** QEMU'da x86 ve ARM64 kabuğu, masaüstü, USB imajı ve PXE hazırlığı. Komutların `build/` içinde biten
    kısmı bir kapıda GERÇEKTEN koşar (imaj üretimi + kabuk hazır satırı). Aygıta yazan komut (ör. `dd`) belgede yalnız uyarıyla ve
    `<AYGIT>` yer tutucusuyla durur, hiçbir betik onu koşmaz.
13. Kullanıcı kılavuzu (`belgeler/KEMGU_OS_Kullanici_Kilavuzu.md`) ile kabuk `yardim` komut listesini karşılaştır: belgelenmemiş komut
    ve var olmayan komut ayrı ayrı kırmızı. Zaten böyle bir kapı varsa yenisini YAZMA, genişlet.

## D. Sürüm ve teslim
14. `belgeler/SURUM_NOTLARI_1.0.md` taslağı: neler var, neler yok, bilinen sınırlar, uyumluluk sözü (H2'den). Ölçüt durumunu
    `KEMGU_1.0_Hedefi.md`'den AKTARMA, ona bağlantı ver.
15. `git merge origin/main` → `## Son tam takım`; `codex77_ilerleme.md`, `codex77_bulgular.md` (C77-xxx, "1.0 sonrası", önerilen LOOP
    metni); draft PR.

## Ek havuz (yalnız 1–15 bittiyse)
1. Kitabın her bölümünün sonuna iki alıştırma ve denetlenen çözümü.
2. `README.md` bağlantılarını ve komutlarını yeni belgelerle tutarlı kıl.
