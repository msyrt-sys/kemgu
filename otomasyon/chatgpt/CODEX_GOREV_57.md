# CODEX GÖREVİ 57 — Masaüstü hedefi 20. adım: konuk kod üreticisinde kapsam %60+, kesirli sayılar ve işlev değerleri; konukta kendini derleme (sabit nokta)

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Dalga 55-56 konukta
`test/kullanici/parcalar/ir_elf.kem` ile LLVM IR'ı x86-64 (ve Dalga 56 C ile AArch64) ELF'e indiren bir kod üreticisi kurdu;
metin, sınır denetimli diziler, yapılar, bölge çağrıları ve `seçimlik`/`sonuç` destekleniyor. Kapsam ölçümü
`docs/drivers/dalga56_kapsam.md` (Dalga 56 başında 49/384 = %12,8). Bu dalga: (1) kapsamı ölçülü biçimde %60'ın üstüne
çıkarmak, (2) konuk kod üreticisinin KENDİ IR'ını konukta derleyip sabit noktaya ulaşmak. Derleyici (`src/`, `selfhost/`,
`stdlib/`, `runtime/kdl_runtime*.c`) KAPSAM DIŞIDIR. **Önce Dalga 56 sonundaki kapsam tablosunu yeniden ölç;** en sık
engelden başla.

**GÜVENLİK DEĞİŞMEZİ (KRİTİK, Dalga 56'dan devam):** dizi erişimi her zaman sınır denetimli; sıfıra bölme, kaydırma
miktarı ve yeni eklenen her panik yolu konakla aynı çıkış kodu ve tanıyla. Yeni her dizi/işaretçi yolu için NEGATİF kâhin
aynı commit'te. `güvensiz` blok ve ham işaretçi (`*T`) desteği eklenirse yalnız `güvensiz` içinde kabul edilir; dışında
açık hata.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-55 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex56_bulgular.md`'ye **C56-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex56_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-55 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex56_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga56`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Kapsam %60+
1. Dalga 56 sonu kapsam tablosunu yeniden ölç (önce sütunu). Hedef: `test/ornekler` + `test/cg_korpus` x86-64 kabulünde
   %60 üstü; her eklenen öğe en az bir yeni kâhin programıyla.
2. **Kesirli sayılar:** `double`/`float` aritmetiği, karşılaştırma, tam↔kesirli dönüşümler (SSE2; AArch64'te FP yazmaçları),
   `yazdir` için kesirli biçimleme konak çalışma zamanıyla bayt bayt aynı (Dalga 53 C52-001 ondalık yuvarlama kâhinini kullan).
3. **İşlev değerleri:** lambda / işlev adı değer olarak (fat value: işlev işaretçisi + ortam), dolaylı çağrı.
4. **Kalan sık engeller:** `alloca %kdl_yetki` (yetki tipleri), `define i1`/`define ptr`/`define {..}` dönüşleri, 64 KiB
   giriş sınırının kaldırılması (akışla okuma) — tabloya göre sırala.
5. Her yeni öğe için NEGATİF örnek (desteklenmeyen biçim → açık hata, yarım ELF yok).

## B. Konukta kendini derleme (sabit nokta)
6. Konakta `ir_elf.kem` → IR (`build/codegen --llvm`) → konukta `ir_elf.elf` ile ELF₁. Konukta ELF₁ aynı IR'ı derler → ELF₂.
   Hedef: ELF₁ ve ELF₂ aynı girdiler için aynı ELF'i üretir; mümkünse ELF₂ == ELF₃ bayt bayt (sabit nokta). Eksik IR öğesi
   varsa A'ya eklenir; ulaşılamazsa ilk engel ölçülü olarak raporlanır.
7. Aynı deney AArch64 konuğunda (Dalga 56 C arka ucu varsa).
8. Ölçüm: kendini derleme süresi ve tepe bellek (konukta), konak `clang -O0` ile karşılaştırmalı.

## C. Kod kalitesi
9. Basit yazmaç tahsisi (doğrusal tarama ya da blok içi), sabit katlama; çıktı ve panik davranışı aynı kalmak koşuluyla.
   Kâhin korpusunun TAMAMI yeniden koşar; hız kazancı ölçülür (Dalga 56 tablosuna karşı).

## D. Teslim
10. Kapsam tablosu önce/sonra; sabit nokta sonucu; performans tablosu.
11. F5 örneklerine kesirli ve lambda kullanan 2 örnek.
12. Dalga 56'dan kalan açık bulgular (`codex56_bulgular.md`).
13. Yük taraması: bu dalgada değişen kapı aileleri.
14. `docs/drivers/dalga57_oz_barindirma.md`: konuk araç zincirinin durumu, KEMGU kaynağından (yalnız konukta) çalışan ELF'e
    kalan mesafe — konuk içi `kemgu.kem` ön ucu ile birleşik zincir için ölçülü yol haritası.
15. İki ardışık yeşil tam takım; `codex57_ilerleme.md`, `codex57_bulgular.md`; draft PR.

## Ek havuz
1. Konukta `.kem` → ELF tek komut (`kemgu derle x.kem`) — konuk ön ucu + kod üreticisi zinciri.
2. F5'te hata satırına atlama (Dalga 56 ek havuzu yapılmadıysa).
3. ELF'te basit hata ayıklama bilgisi (işlev adı → adres tablosu) ve panik çıktısında işlev adı.
