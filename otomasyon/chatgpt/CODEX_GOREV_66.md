# CODEX GÖREVİ 66 — KEMGU Gizli Hat: kuantuma dayanıklı iki cihaz arası şifreli bağlantı (OTP + PSK)

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı). Mevcut kripto:
`drivers/kripto/` (aes_gcm, ozet, p256, rsa_dogrula, x509, rastgele_x86), ChaCha20-Poly1305 `drivers/ag/tls_kayit.kem`
(`tls_chacha_*`) ve `drivers/ag/ssh_sifre.kem` (`ssh_chacha_*`) içinde AYRI AYRI yazılmış.

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Kullanıcı iki KEMGU
cihazı (gerçek HP G6 ve Spark'taki KEMGU) arasında kuantum bilgisayara dayanıklı haberleşme istiyor. Tasarım ilkesi:
kuantum açık anahtarlı kriptoyu (RSA, ECC, DH) kırar; önceden paylaşılmış simetrik anahtar ve one-time pad AYAKTA KALIR.
Cihazlar bir kez fiziksel olarak buluşur (USB bellekle anahtar paylaşımı), sonra ağ üzerinden haberleşir. İki kip:
- **OTP kipi** (bilgi kuramsal güvenlik): paylaşılan rastgele "anahtar defteri"nden her bayt BİR KEZ kullanılır; ileti
  `C = M ⊕ K`, doğrulama Poly1305 ile — her ileti için defterden ALINAN taze 32 baytlık tek kullanımlık anahtarla
  (Wegman–Carter; anahtar asla yeniden kullanılmaz). Defter tükenince hat KAPANIR, PSK'ya SESSİZCE düşmez.
- **PSK kipi**: 256 bitlik paylaşılmış anahtar + HKDF-SHA256 oturum anahtarları + ChaCha20-Poly1305 (RFC 8439).

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 66 dakikada ilerlemezse `codex66_bulgular.md`'ye kısa not yazıp geç.
**Kripto kuralları:** kendi ilkel tasarımı YOK (yalnız standart yapılar); her ilkel resmî test vektörleriyle (RFC 8439,
RFC 5869, FIPS 180-4) doğrulanır; gizli veriye bağlı dal/indeks YOK — etiket karşılaştırması sabit zamanlı (mümkünse dilin
`sabitsüre` tipiyle; derleyiciye DOKUNMA); her güvenlik özelliği için negatif test + sabotaj (kuralı kaldır → test kırmızı).
Test anahtarları yalnız test geçici dizininde üretilir; kullanıcının anahtarları/SSH kimliği ile İLGİSİ YOK. Gerçek ağ YOK:
iki cihaz QEMU soket/kullanıcı ağı ile.

**DALGA TABANI:** Bu dal, dalga 65 dalının (`eb479727242bb661571d01cc48ef63fc9d4eb3d2`) üstünde başlar; dalga 65 PR'ı henüz main'e birleşmemiş olabilir —
bu BEKLENEN durumdur (dalgalar üst üste bindiriliyor). Teslimden (son tam takımdan) önce `git merge origin/main` yap;
rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_66/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex66_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-65 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex66_bulgular.md`'ye **C66-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex66_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga66` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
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
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga66`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Ortak ilkeller
1. `drivers/kripto/chacha20_poly1305.kem`: ChaCha20 blok/akış, Poly1305, AEAD (RFC 8439 §2.3–2.8 vektörlerinin TAMAMI).
   `tls_kayit.kem` ve `ssh_sifre.kem` bu modülü kullanacak şekilde taşınır (yinelenen kod silinir); TLS/SSH kapıları
   değişmeden yeşil.
2. HKDF-SHA256 (RFC 5869 vektörleri), sabit zamanlı karşılaştırma `kripto_esit_sabit` (+ zaman değil YAPI sınaması:
   erken dönüş yok — ast/kaynak denetimi veya sayaçlı sahte bellek).
3. Rastgelelik: x86 RDRAND/RDSEED (mevcut) + ARM64 `RNDR` (varsa) + virtio-rng; kaynak yoksa anahtar ÜRETİMİ reddedilir
   (zayıf kaynağa düşme yok). `gizli rastgele rapor`.

## B. Anahtar defteri (OTP)
4. Defter biçimi `KGDEFTER1`: başlık (sürüm, defter kimliği, boyut, yön bölgeleri), iki YÖN bölgesi (A→B ve B→A ayrı;
   iki taraf aynı baytı asla kullanmaz), kalıcı kullanım imleci. **Önce imleci ilerlet ve diske kaydet, sonra kullan**
   (çökme anında yeniden kullanım İMKANSIZ — çökme benzetimli test: kayıttan sonra/önce kesinti).
5. Kullanılan bölgenin üzerine yazılması (silme), tükenme eşiği uyarısı, tükenince hat kapanır (negatif test).
6. Defter üretimi: KEMGU'da `gizli defter uret <MiB>` (iki kopya: `/diskler/usbXpY/gizli/A.kgd`, `B.kgd`) + konak tarafı
   `tools/gizli/defter_uret.py` (os.urandom; Linux'ta USB'ye yazmak için — betik yolu ARGÜMANDIR, cihaz aramaz).

## C. Gizli Hat protokolü (UDP)
7. Çerçeve: sürüm, kip (OTP/PSK), defter/anahtar kimliği, yön, sıra no, (OTP) defter konumu, şifreli yük, 16 bayt etiket.
   Başlık AEAD ek verisi / OTP'de MAC girdisi. Tekrar (replay) penceresi, sıra dışı kabul sınırı.
8. Kip düşürme (downgrade) koruması: kip ve kimlik etikete bağlı; OTP bekleyen taraf PSK çerçevesini REDDEDER.
9. PSK oturumu: iki yönlü nonce değişimi + HKDF ile oturum anahtarları, belirli ileti/bayt sonrası yeniden anahtarlama.
10. Kabuk: `gizli dinle <port>`, `gizli gonder <ip> <port> <metin>`, `gizli dosya <ip> <port> <yol>`, `gizli durum`
    (kalan defter, sıra no, reddedilen çerçeve sayıları ve nedenleri).

**→ 10. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## D. Sınama
11. İki QEMU KEMGU'su (x86_64 ↔ ARM64, QEMU `-netdev socket`/udp) arasında iki kipte mesaj + 1 MiB dosya; kâhin:
    alınan bayt-bayt aynı, defter imleçleri iki tarafta tutarlı.
12. Saldırı kâhinleri: bit çevirme (etiket reddi), tekrar oynatma, sıra dışı, kesilmiş çerçeve, yanlış defter kimliği,
    kip düşürme, tükenmiş defter, aynı defter konumunun ikinci kullanımı — hepsi reddedilir ve `gizli durum`da sayılır.
13. Eğitim belgesi `belgeler/Gizli_Hat.md`: tasarım, tehdit modeli (neyi korur/korumaz: uç cihaz ele geçirilirse,
    trafik analizi, defter fiziksel çalınırsa), ve neden XOR ile üç geçişli "iki kilitli sandık" (Shamir three-pass)
    protokolünün güvensiz olduğu — üç iletiyi XOR'layan dinleyicinin M'yi bulduğunu gösteren küçük bir test.

## E. Teslim
14. `docs/drivers/g6_dalga66_sinama.md`: Claude'un G6 (gerçek KEMGU, 10.57.0.x) ↔ Spark (QEMU ARM64 KEMGU, kullanıcı ağı
    `hostfwd=udp::PORT-:PORT`) sınama adımları ve beklenen satırlar; `git merge origin/main` → `## Son tam takım` (yeşil);
    `codex66_ilerleme.md`, `codex66_bulgular.md`; draft PR.

## Ek havuz
1. ML-KEM-768 (FIPS 203) + X25519 hibrit anahtar kuruluşu (yüz yüze buluşmadan PSK üretimi) — FIPS 203 vektörleri.
2. Gizli Hat üzerinden uzak kabuk (`gizli kabuk`), komut başına onay listesi.
3. Defter tüketimi ölçümü: ileti başına ek yük (etiket anahtarı 32 + MAC 16 bayt) tablosu.
