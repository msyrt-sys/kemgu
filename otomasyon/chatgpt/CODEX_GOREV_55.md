# CODEX GÖREVİ 55 — Masaüstü hedefi 18. adım: konukta yerel kod üreticisi, düzenleyicide derle-çalıştır, G6 ses ve USB riskleri

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Onaylayıcı tam takım YALNIZ Spark'ta: `make -k -j10 --output-sync=target test_tumu_olcum`.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Fiziksel hedefler
HP EliteDesk 800 G6 Mini (Comet Lake, Q470) ve ThinkCentre M900 Tiny (Skylake, Q170). Dalga 54 G6 farklarını, deneysel
Comet Lake I219'u, PCI 16550 / AMT SOL konsolunu ve KAVRAM KANITI olarak konukta LLVM IR → x86_64 ELF yolunu kurdu
(`test/kullanici/parcalar/ir_elf.kem`, `docs/drivers/dalga54_oz_barindirma.md`: yalnız tek parametreli yardımcı +
sabit argümanlı main + doğrusal tamsayı işlemleri). Bu dalga: (1) o yolu küçük gerçek programları derleyebilecek bir
konuk içi kod üreticisine büyütmek, (2) bunu düzenleyiciye bağlamak, (3) G6'da ilk açılışta en olası iki sorun kaynağını
(cAVS/HDA ve xHCI) önceden azaltmak. **Önce var olanı ölç;** yeniden yazma. Derleyici (`src/`, `selfhost/`) KAPSAM
DIŞIDIR; konuk içi kod üreticisi kullanıcı alanı aracıdır (`test/kullanici/**`, `runtime/*.kem`).

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`. **Bu KAPSAM satırı `AGENTS.md`
"İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı; Dalga 31-54 aynı kapsamla birleştirildi). PR kapsam
denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex55_bulgular.md`'ye **C55-xxx**, en küçük tekrar üretimi + C/self çıktısı),
derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i. **`runtime/kem_heap.kem` ve
`runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.
SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine (Intel e1000e/igb, RTL8139,
`dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) bu dalgada GİRME — onları Claude koşuyor. Makine kodu dökümü (objdump,
onaltılık döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex55_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-54 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex55_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`
  (yalnız Spark; koşucu kullanma); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam
  takım koşma. Takımdan önce `build/*.??????`, `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga55_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga55`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Konukta yerel kod üreticisi — ÖNCE BU
1. **Kapsam genişletme:** `ir_elf.kem`'i, self-host derleyicinin `--llvm` çıktısının şu alt kümesini işleyecek biçimde
   büyüt: birden çok işlev ve parametre, `icmp` + koşullu/koşulsuz `br`, `phi`, `alloca`/`load`/`store` (yerel
   değişkenler), `call`/`ret`, tam32/tam64 aritmetiği ve karşılaştırmalar, `sdiv`/`srem` (sıfıra bölme paniği C ile aynı).
   Yazmaç tahsisi basit olabilir (her SSA değeri yığında); doğruluk önce, hız sonra.
2. **Çalışma zamanı bağlama:** derlenen programın `yazdir_tam` / `yazdir_metin` benzeri en az iki çıktı yerleşiğini ve
   çıkış kodunu kullanabilmesi için konuk kullanıcı alanı çalışma zamanına bağlama (sabit adresli tablo ya da küçük
   bağlayıcı). Desteklenmeyen IR öğesi görülürse araç açık hata verir; yarım ELF üretmez.
3. **Kâhin:** `test/ornekler/` ve `test/cg_korpus/` altından bu alt kümeye giren en az 10 program (fibonacci, faktöriyel,
   gcd, asal sayma vb.) seçilir; her biri (a) konakta `build/codegen --llvm` + clang ile derlenip çalıştırılır, (b) konukta
   KEMGU araçlarıyla `.kem` → IR → ELF derlenip çalıştırılır; çıkış kodu ve standart çıktı BAYT BAYT aynı. İki derleyiciyle
   kurulmuş iki araç ELF'i. Desteklenmeyen programın açık hatayla reddedildiği NEGATİF örnekler de.
4. Ölçüm: konukta derleme süresi, ELF boyutu, çalışma süresi (konakta -O0 clang çıktısıyla oranı) tablosu.

## B. Düzenleyicide derle-çalıştır
5. Düzenleyicide F5: açık `.kem` dosyasını konukta derleyip (A bölümü) çalıştırır, çıktıyı alt panelde gösterir; derleme
   hatası F7 tanılarıyla aynı biçimde; desteklenmeyen dil öğesinde hangi öğenin desteklenmediği okunur iletiyle.
6. Örnekler klasörüne (Dalga 52 `kemgu --ornekler`) F5 ile çalışan 5 program ve kısa açıklamaları.

## C. G6 ilk açılış riskleri
7. **cAVS / HDA uyum kipi:** Comet Lake ses denetleyicisi (8086:06c8 bekleniyor) DSP'li cAVS'dir; HDA sürücüsünün
   DSP kipindeki bir denetleyiciyi tanıyıp zarif biçimde atlaması (asılmadan, Dalga 48 bekçisiyle) ve HDA uyum kipindeyse
   çalışması. QEMU'da sınıf kodu/kimlik benzetimiyle her iki dal sınanır; donanım raporu hangi dalın seçildiğini yazar.
8. **xHCI farkları:** Comet Lake PCH xHCI (kimlik DOĞRULANACAK) için bilinen yazılım gereksinimlerini (ör. port sahipliği,
   güç yönetimi) belgeden çıkar; mevcut xHCI sürücüsünün bunları sağlayıp sağlamadığını ölç, eksikleri ekle ya da
   `belgeler/G6_Mini_Donanim.md`'de risk olarak yaz.
9. Donanım raporuna "ilk açılış için risk özeti" bölümü (ses, USB, ağ, ekran: hangi yolun seçildiği, hangisinin deneysel).

## D. Teslim
10. ARM64 paritesi: konuk içi kod üreticisinin ARM64 karşılığı için fizibilite notu (uygulama zorunlu değil).
11. Kılavuz: konukta derleme ve F5, G6 risk özeti.
12. Performans: A bölümü ölçüm tablosu.
13. Dalga 54'ten kalan açık bulgular (`codex54_bulgular.md`).
14. Yük taraması: yalnız bu dalgada değişen kapı aileleri.
15. `docs/drivers/dalga55_oz_barindirma.md`: desteklenen IR alt kümesi, sınırlar ve sonraki adım önerisi.
16. M900 ve G6 karşılaştırmalı ilk açılış listesini güncelle.
17. İki ardışık yeşil tam takım; `codex55_ilerleme.md`, `codex55_bulgular.md`; draft PR.

## Ek havuz
1. Konuk içi kod üreticisinde basit sabit katlama ve ölü kod eleme (çıktı aynı kalmak koşuluyla).
2. F5 çıktısında çalışma süresi ve bellek kullanımı.
3. Konukta derlenen programı masaüstüne uygulama kısayolu olarak ekleme.
