# CODEX GÖREVİ 39 — Masaüstü hedefi 3. adım: TLS 1.3 istemcisi ve HTTPS

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef, seri konsollu
bir x86_64 UEFI mini PC'de kullanılabilir masaüstü. Dalga 36 şifreleme temellerini (SHA-256/512, HMAC, HKDF, X25519,
Ed25519, DRBG), Dalga 37 RFC-doğru ChaCha20-Poly1305 ve SSH istemcisini, Dalga 38 x86 test koşucusu altyapısını getirdi (KOSUCU tanımlıysa
`make test_tumu_bolunmus` kullan; değilse yerel takım). Bu dalga bir **TLS 1.3 istemcisi** yazar ve
`indir` komutuna HTTPS ekler. Tüm testler yalnız bu makinede, QEMU konuğu → QEMU user ağı → konakta **yalnız 127.0.0.1'e
bağlanan** test sunucuları arasında koşar; dış ağa ÇIKILMAZ (gerçek web sitelerine bağlanma YOK).

**Kâhin sunucular (konak, root GEREKMEZ):** OpenSSL 3.0.13 `openssl s_server -tls1_3 -accept 127.0.0.1:<port> -www` ve
Python `ssl` (TLS 1.3 destekli) ile yazılmış küçük HTTPS sunucusu. Sertifika zinciri `build/` altında `openssl` ile üretilen
test kök CA'sı + ara CA + sunucu sertifikası (RSA-2048, ECDSA P-256 ve Ed25519 çeşitleri); test kökü konuğa ayrı bir güven
deposu olarak verilir. Konağın `/etc/ssl/certs/ca-certificates.crt` dosyası (121 kök) yalnız ayrıştırma testi ve imajdaki
varsayılan güven deposu için kopyalanabilir; dış ağa bağlanılmaz.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, ve `stdlib/kripto/` (yeni dosyalar; mevcut dosyalarda
yalnız açık bir kusur düzeltmesi, bulguya yazarak). Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/` diğer dizinleri,
`runtime/kdl_runtime*.c` — kusuru `codex39_bulgular.md`'ye **C39-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri (`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`, `test/lex_korpus`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek seri/ağ aygıtları.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını
YÜKSELTME.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex39_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 31-38 ile aynı — doğru uygulandı, sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (kapının ayırt edici olduğunu gösteren bilinçli hata enjeksiyonu)
  + ayrı commit + `codex39_ilerleme.md` notu. Özelliği gerçekten ekle.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`,
  sonuç `## Ara tam takım N` başlığıyla. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Yeni komut eklediğinde kılavuz ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga39`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Şifreleme ekleri
1. AES-128/256-GCM (NIST SP 800-38D vektörleri + konak `cryptography` kâhini). Dalga 33'ün `drivers/blok/aes_xts.kem` AES
   çekirdeğini YENİDEN KULLAN (ikinci AES yazma); GHASH sabit zamanlı (tablo indeksli değil).
2. Büyük sayı aritmetiği (çarpma, Montgomery modüler üs alma, karşılaştırma; sabit zamanlı yollar `sabitsüre<T>`) ve RSA
   PKCS#1 v1.5 + RSA-PSS imza DOĞRULAMASI (RFC 8017 vektörleri). Depoda bir büyük sayı kodu varsa önce onu ölç ve kullan.
3. ECDSA P-256 imza doğrulaması (NIST CAVP vektörleri); SHA-384 (sertifika zincirlerinde yaygın).

## B. X.509 ve güven
4. ASN.1 DER ayrıştırıcısı (uzunluk sınırlı, iç içe derinlik sınırlı; bozuk girdide panik YOK — tohumlu 10.000 girdili bulanık
   test) ve X.509 v3 sertifika ayrıştırma: konu/yayıncı, geçerlilik tarihleri, açık anahtar, SAN (DNS adları), basicConstraints,
   keyUsage.
5. Zincir doğrulama: sunucu sertifikası → ara → güven deposundaki kök; imza, tarih (konuğun saati; RTC), ad eşleme (SAN,
   joker yalnız en sol etikette), basicConstraints CA. Negatif şekiller: süresi dolmuş, yanlış ad, kendinden imzalı, yanlış
   imzalı ara, CA olmayan ara → her biri ayrı ve açık Türkçe hata.
6. Güven deposu: PEM paketi ayrıştırma; imajda varsayılan depo + kullanıcı deposu (`/ev/.guven/`); `guven ekle/listele`.

## C. TLS 1.3 (RFC 8446)
7. Kayıt katmanı ve el sıkışma durum makinesi: ClientHello (SNI, supported_versions, key_share X25519, signature_algorithms,
   ALPN `http/1.1`), ServerHello, HelloRetryRequest, anahtar takvimi (HKDF), EncryptedExtensions, Certificate,
   CertificateVerify, Finished; şifre takımları `TLS_AES_128_GCM_SHA256` ve `TLS_CHACHA20_POLY1305_SHA256`.
8. Uygulama verisi, KeyUpdate, close_notify, uyarılar; bozuk/yeniden sıralanmış kayıt → uyarı + bağlantı kapanışı.
   Kâhin: `openssl s_server -tls1_3` ile iki şifre takımı; `-keylogfile` ile konak tarafında trafiğin çözülüp doğrulanması.
9. Negatif: sürüm düşürme denemesi (yalnız TLS 1.2 sunan sunucu → açık "TLS 1.3 desteklenmiyor" hatası), yanlış Finished,
   yanlış CertificateVerify imzası, beklenmeyen ileti türü.

## D. HTTPS ve kullanıcı yüzü
10. `indir https://...`: TLS üzerinden HTTP/1.1 (Dalga 34 chunked/gzip/aralık dahil); yönlendirme (301/302) en fazla 5; `-k`
    yalnız açık bayrakla doğrulamasız (büyük uyarı).
11. `tls dene ana_makine[:port]`: el sıkışma ayrıntıları (sürüm, şifre takımı, sertifika zinciri, ALPN) — teşhis aracı.
12. Masaüstü: basit bir metin/HTML görüntüleyici penceresi `indir` çıktısını gösterir (HTML yalnız etiketleri soyulmuş metin
    olarak; tarayıcı DEĞİL).

## E. Sağlamlık, performans, ARM
13. Tohumlu bulanık el sıkışma (bozulmuş sunucu iletileri, 10.000 durum): konuk panik etmez, bağlantı açık hatayla kapanır.
14. Anahtar malzemesinin oturum sonunda sıfırlanması (QMP bellek kâhini); gizli yollarda `sabitsüre<T>`.
15. HTTPS indirme hızı (8 MiB, iki şifre takımı, x86 ve ARM, iki derleyici); darboğaz ölçülerek bulguya.
16. ARM'da TLS ve `indir https` paritesi.

## F. Teslim
17. Kullanıcı kılavuzu "HTTPS ve sertifikalar" bölümü; her örnek bir kapıda.
18. Mutasyon envanteri; iki ardışık tam takım; `codex39_ilerleme.md`, `codex39_bulgular.md`; draft PR.

## Ek havuz
1. TLS oturum yeniden başlatma (PSK, bilet) — 0-RTT HARİÇ.
2. `X25519MLKEM768` YOK (kapsam dışı); bunun yerine `secp256r1` key_share (P-256 ECDHE).
3. OCSP zımbalama yanıtının ayrıştırılması (doğrulama yalnız bilgi amaçlı).
4. SSH istemcisinde `ecdsa-sha2-nistp256` sunucu anahtarı (P-256 doğrulaması artık var).
