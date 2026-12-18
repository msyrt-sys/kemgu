# CODEX GÖREVİ 56 — Masaüstü hedefi 19. adım: konuk kod üreticisinde diziler, metin ve yapılar; ARM64 arka ucu; kapsam ölçümü

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Dalga 55 konukta
`test/kullanici/parcalar/ir_elf.kem` ile tamsayı işlevleri, dallanma ve `phi`yi x86-64 ELF'e indirdi; 12 programlık kâhin
(`tests/qemu/dalga55_korpus.py`) konak clang çıktısıyla bayt bayt karşılaştırıyor; düzenleyicide F5 var. Bu dalga alt kümeyi
GERÇEK programların çoğunu kapsayacak biçimde büyütür. Derleyici (`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c`)
KAPSAM DIŞIDIR; konuk kod üreticisi ve onun konuk çalışma zamanı kullanıcı alanı aracıdır (`test/kullanici/**`, `runtime/*.kem`).
**Önce ölç:** hangi `test/ornekler` programları hangi IR öğesi yüzünden reddediliyor — en sık eksikten başla.

**GÜVENLİK DEĞİŞMEZİ (KRİTİK):** KEMGU'da dizi erişimi HER ZAMAN sınır denetimlidir (`i < 0` ve `i >= boyut` → panik;
`kdl_runtime.c` ile aynı davranış ve çıkış kodu). Konuk çalışma zamanında denetimsiz dizi erişimi EKLEMEK bellek güvenliği
gerilemesidir; her yeni dizi yolu için sınır-dışı okuma/yazma NEGATİF kâhini (panik, konakla aynı çıkış kodu) aynı commit'te.
Sıfıra bölme ve kaydırma miktarı panikleri de konakla aynı.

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

## A. Kapsam ölçümü — ÖNCE BU
1. `test/ornekler/*.kem` ve `test/cg_korpus/*.kem` için konuk kod üreticisinin kabul/red tablosu: her red için ilk
   desteklenmeyen IR öğesi (`call @kdl_dizi_*`, `getelementptr`, `%struct`, `@.str`, `fadd` …). En sık 10 eksik, program
   sayısıyla birlikte `docs/drivers/dalga56_kapsam.md`ye. Bu tablo dalga sonunda yeniden ölçülür (önce/sonra).

## B. Konuk çalışma zamanı ve IR genişletmesi
2. **Metin:** `@.str` sabitleri, `kdl_metin_*` çağrılarının en sık kullanılanları (birleştir, uzunluk, eşit, kes), `yazdir`.
3. **Diziler:** `Dizi<T>` heap temsili konaktaki `KdlDizi` ile aynı düzende; `dizi_ekle/al/yaz/boyut`; SINIR DENETİMİ +
   negatif kâhin (yukarıdaki değişmez).
4. **Yapılar:** `%struct` yerel/parametre/dönüş, `getelementptr` alan erişimi, `alloca`/`load`/`store`.
5. **Bölge çağrıları:** konaktaki bölge çalışma zamanının (`kdl_bolge_*`) konukta en küçük doğru karşılığı (bump ayırıcı +
   bölge sonunda serbest); sızıntı olmadığı uzun döngülü bir programla ölçülür.
6. `seçimlik`/`sonuç` ile `eşleş` (IR'da yapı + dallanma olarak gelir) — B4'ten sonra kendiliğinden gelmiyorsa ekle.
7. Kâhin: Dalga 55 kâhinine en az 25 YENİ program (A tablosundan, B ile kabul edilenler); çıkış kodu + stdout konak clang
   ile bayt bayt; IR'nin konakta ve konukta aynı olduğu da denetlenir. Her yeni öğe için en az bir NEGATİF (desteklenmeyen
   öğe → açık hata, yarım ELF yok).

## C. ARM64 arka ucu
8. Dalga 55 fizibilite notuna göre konuk kod üreticisinin AArch64 arka ucu (aynı IR alt kümesi): ARM `virt` konuğunda aynı
   kâhin. Kayıt tahsisi basit olabilir; AAPCS64 çağrı kuralı.
9. Arka uç seçimi IR'daki `target triple`dan; yanlış mimari IR'ı açık hatayla reddedilir.

## D. Teslim
10. A tablosunun önce/sonra karşılaştırması (kabul edilen program yüzdesi).
11. F5 örneklerine dizi ve metin kullanan 3 örnek.
12. Performans: konukta derleme süresi / ELF boyu / çalışma süresi (konak -O0 oranı) — Dalga 55 tablosuyla karşılaştırmalı.
13. Dalga 55'ten kalan açık bulgular (`codex55_bulgular.md`).
14. Yük taraması: bu dalgada değişen kapı aileleri.
15. `docs/drivers/dalga56_oz_barindirma.md`: desteklenen IR alt kümesi, sınırlar, konukta `ir_elf.kem`'in KENDİSİNİ derlemeye
    kalan mesafe (hangi IR öğeleri eksik — ölçülü).
16. İki ardışık yeşil tam takım; `codex56_ilerleme.md`, `codex56_bulgular.md`; draft PR.

## Ek havuz
1. Konuk kod üreticisinde basit yazmaç tahsisi (yığın yerine; çıktı aynı kalmak koşuluyla) ve ölçülen hız kazancı.
2. F5'te derleme hatasında satır/sütuna atlama.
3. Konukta `ir_elf.kem`in kendisini derleme denemesi (kısmi başarı da kayda değer; ilk red nedeni yazılır).
