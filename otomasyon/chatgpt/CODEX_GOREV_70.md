# CODEX GÖREVİ 70 — Kuantum sonrası kripto: ML-KEM-768 + ML-DSA-65 ve hibrit Gizli Hat el sıkışması

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 66 (Gizli Hat:
`belgeler/Gizli_Hat.md`, `drivers/kripto/`, `tools/gizli/Hibrit.java`).

**Bağlam:** KEMGU eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Dalga 66 Gizli Hat'ı OTP ve PSK kiplerinde kurdu;
ikisi de önceden paylaşılmış sır ister. Bu dalga, önceden sır paylaşmadan kuantuma dayanıklı oturum kurmayı ekler:
**ML-KEM-768 (FIPS 203)** anahtar kapsülleme + **X25519** hibrit (ikisi birden kırılmadıkça güvenli) ve kimlik doğrulama
için **ML-DSA-65 (FIPS 204)** imzası. Savunma amaçlı, standart algoritmaların doğru ve sabit süreli uygulanmasıdır.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 70 dakikada ilerlemezse `codex70_bulgular.md`'ye kısa not yazıp geç.
**İndirme YOK.** Resmî test vektörleri indirilemez; kâhin, makinede KURULU olan **OpenJDK 25**'tir (`java -version` →
25.0.5.1; `KeyPairGenerator/KEM "ML-KEM-768"`, `Signature "ML-DSA-65"`, `KeyAgreement "X25519"`). Dalga 66'nın
`tools/gizli/Hibrit.java` deseni örnek alınır. Deterministik vektör için JDK'nın `SecureRandom`'unu sabit tohumlu
(`SecureRandom.getInstance("DRBG")` değil; kendi `SecureRandom` alt sınıfınla tohum baytlarını ver) besle ve KEMGU'ya aynı
tohumu (d, z, m / ξ, rnd) ver: anahtarlar, şifre metinleri, ortak sırlar ve imzalar BAYT BAYT eşit olmalı.
Java `--check`/derleme gerekiyorsa `javac` + `java` yerel; yoksa (ölç) `java Dosya.java` tek dosya kipi.

**DALGA TABANI:** Bu dal dalga 68 dalının (`93e316316237b9f28fd59113745b3ea71be544f2`, kararlılık) üstünde başlar; dalga 68 PR'ı main'e henüz girmemiş
olabilir — beklenen durum. Dalga 66 (Gizli Hat) main'e girmiş ya da girmek üzeredir; onun kodu bu dalgada GENİŞLETİLİR.
**Dalga 69 AYNI ANDA ayrı bir Codex oturumunda çalışıyor** (paralel): onun alanına DOKUNMA — `drivers/mavlink/**`,
`tests/drivers/mavlink/**`, `tests/qemu/*mavlink*`, `belgeler/KEMGU_Drone_Baglantisi.md`, kabuk `mavlink` komutları,
Gizli Hat UART çerçevelemesi. Gizli Hat'ın ortak dosyalarında (`drivers/kripto/**`, `drivers/ag/gizli*`) yalnız YENİ
dosya/işlev ekle; var olan işlevlerin imzasını DEĞİŞTİRME (dalga 69 onları kullanıyor). Tam takımlar Spark'ta kilitle
sıraya girer; bekleme normaldir. Teslimden (son tam takımdan) önce `git merge origin/main`; rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_64/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex70_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-66 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex70_bulgular.md`'ye **C70-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex70_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga70` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
  `test/kapi_haritasi.tsv`'ye doğru kapılarla ekle (`python3 tools/kapi/kapi_haritasi.py --yaz`), seçiciyi yeniden koş.
  Notta seçilen kapı sayısını ve rc'yi yaz.
- **TAM TAKIM BU DALGADA YALNIZ İKİ KEZ:** (1) 10. bölümden hemen sonra `## Ara tam takım 10`; (2) teslimden önce,
  `git merge origin/main` sonrasında `## Son tam takım`. İkinci onay takımını entegrasyon betiği koşar — "iki ardışık
  yeşil tam takım" ARTIK İSTENMEZ. Kırmızı tam takımdan sonra: kırmızı kapıları tek başına düzelt/koş, sonra BİR tam takım
  daha (bu durumda üçüncü takım serbesttir). Aynı anda birden fazla tam takım koşma. Takımdan önce `build/*.??????`,
  `build/kemgu-py.*` ve `__pycache__` temizlenir (`rm -rf`).
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Görsel bölümlerde örnek ekran görüntüsü `docs/drivers/dalga56_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga70`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Yapı taşları
1. SHA3-256/512, SHAKE128/256 (Keccak-f[1600]) — `drivers/kripto/keccak.kem`; FIPS 202 örnek değerleri (boş girdi, "abc",
   200 bayt 0xa3) ve JDK `MessageDigest "SHA3-256"` ile rastgele 200 girdi karşılaştırması.
2. X25519 (RFC 7748) — dalga 66'da yoksa ekle (varsa yeniden kullan, ölç): RFC 7748 §5.2 vektörleri + 1000 yineleme +
   JDK karşılaştırması; sabit süreli merdiven (dallanmasız cswap).

## B. ML-KEM-768 (FIPS 203)
3. NTT/ters NTT (q=3329, ζ=17), Barrett/Montgomery indirgeme, sıkıştırma/açma, ByteEncode/Decode_d, SamplePolyCBD_η,
   SampleNTT (SHAKE128 reddetme örneklemesi). Her işlev için birim testi.
4. K-PKE KeyGen/Encrypt/Decrypt; ML-KEM KeyGen_internal(d,z), Encaps_internal(ek,m), Decaps (örtük ret: bozuk şifre metni →
   J(z‖c) — sabit süreli seçim). Girdi doğrulama (ek modül denetimi, dk karma denetimi).
5. JDK kâhini: 100 tohum için ek/dk/c/K bayt bayt eşit; KEMGU kapsüller ↔ JDK açar ve tersi; bozuk c → iki tarafta aynı
   örtük ret anahtarı. Sabotaj: CBD η, NTT bir ζ, örtük ret seçimi tek tek bozulunca kırmızı.

**→ 5. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## C. ML-DSA-65 (FIPS 204)
6. KeyGen_internal(ξ), Sign_internal (deterministik ve rnd'li), Verify; ExpandA/S/Mask, Power2Round, Decompose, HighBits/
   LowBits, MakeHint/UseHint, SampleInBall; norm sınırları ve reddetme döngüsü (sınırlı yineleme sayacı + tanı).
7. JDK kâhini: 50 tohum × 3 ileti için pk/sk/imza eşit; KEMGU imzalar ↔ JDK doğrular ve tersi; bozuk imza/ileti/pk reddi.

## D. Hibrit Gizli Hat
8. Yeni kip `--kip hibrit`: el sıkışması X25519 + ML-KEM-768 (X25519MLKEM768 sırası, birleştirici: HKDF-SHA256 her iki
   ortak sır + transkript karması), her iki uç ML-DSA-65 ile transkripti imzalar; güvenilen açık anahtarlar dosyası
   (`gizli guven ekle <ad> <pk-dosya>`, parmak izi gösterimi). Sonra dalga 66'nın ChaCha20-Poly1305 oturumu ve anahtar
   yenilemesi. OTP/PSK kipleri değişmez.
9. Saldırı kâhinleri: ortadaki adam (güvenilmeyen anahtar) reddi, transkript değişikliği, tekrar, kip düşürme (hibrit
   beklenirken PSK önerilmesi) reddi, yalnız X25519 ya da yalnız ML-KEM kısmının bozulması → oturum kurulmaz.
10. İki QEMU (x86 ↔ ARM64) arasında hibrit kipte ileti + 1 MiB dosya; `tools/gizli/Hibrit.java` ile KEMGU ↔ JDK
    arası el sıkışması (JDK tarafı Python/Java benzetici uç).
11. Performans ve sabit süre: KeyGen/Encaps/Decaps/Sign/Verify süreleri (QEMU TCG + varsa KVM), yığın kullanımı; gizli
    veriye bağlı dallanma/indeks taraması (dalga 66'nın sabit süre denetimini genişlet). `belgeler/Gizli_Hat.md`e hibrit
    kip bölümü + `docs/drivers/g6_dalga70_sinama.md` (G6 ↔ Spark hibrit deneme planı; Claude koşar).

## E. Teslim
12. `git merge origin/main` → `## Son tam takım` (yeşil); `codex70_ilerleme.md`, `codex70_bulgular.md`; draft PR.

## Ek havuz
1. SLH-DSA (FIPS 205) SHAKE-128s doğrulaması (JDK'da yoksa yalnız yapı + öz-tutarlılık; bunu açıkça yaz).
2. ML-KEM-1024 / ML-DSA-87 parametre setleri.
