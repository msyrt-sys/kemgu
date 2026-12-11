# CODEX GÖREVİ 37 — Masaüstü hedefi 2. adım: SSH istemcisi (Spark'taki Claude Code'u KEMGU'dan kullanmak)

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap; `calistir_u045_tavan` T045 sayar).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef, seri konsollu
bir x86_64 UEFI mini PC'de kullanılabilir masaüstü. Dalga 36 seri döngü, ağdan açılış, terminal öykünücüsü ve şifreleme
temellerini (SHA-512, HKDF, X25519, Ed25519, ChaCha20-Poly1305, DRBG) getirdi. Bu dalga bir **SSH istemcisi** yazar: KEMGU
terminal penceresinden geliştirme makinesine (Spark) bağlanıp orada etkileşimli bir oturum (ör. bir kabuk ya da Claude Code)
kullanmak. Tüm testler yalnız bu makinede, QEMU konuğu → QEMU user ağı → konakta **yalnız 127.0.0.1'e bağlanan** test
sunucuları arasında koşar; dış ağa ÇIKILMAZ.

**Kâhin sunucular (konak, root GEREKMEZ):**
- `paramiko` 2.12 ile Python test sunucusu (parola ve açık anahtar doğrulaması, pty, kabuk kanalı, pencere boyutu, exec,
  ortam değişkeni; kanal içinde sahte bir kabuk — gerçek komut ÇALIŞTIRMAZ).
- OpenSSH 9.6 `sshd` birlikte çalışabilirlik kâhini: root'suz, `-D -e -f build/.../sshd_config`, `ListenAddress 127.0.0.1`,
  yüksek port, `build/` altında üretilmiş test anahtarları, `UsePAM no`, `PasswordAuthentication no`, yalnız test anahtarına
  izin veren `AuthorizedKeysFile`, ve **`ForceCommand` ile zararsız bir test betiği** (girdiyi yankılayan/terminal boyutunu
  bildiren Python betiği). Kâhin bittiğinde sunucu süreci ve anahtarlar silinir. Kullanıcının gerçek `~/.ssh` dizinine,
  gerçek `authorized_keys`ine ve sistem sshd yapılandırmasına DOKUNMA.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, ve `stdlib/kripto/` (bu dalgada mevcut dosyalar
dahil — bkz. bölüm 0; `stdlib/` altındaki diğer dizinler kapsam dışı).
Kapsam DIŞI: derleyici (`src/`, `selfhost/`, mevcut `stdlib/` dosyaları, `runtime/kdl_runtime*.c` — kusuru
`codex37_bulgular.md`'ye **C37-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici fikstürleri (`test/moduller`,
`test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`, `test/lex_korpus`), `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`,
fiziksel makine, root/sudo, dış ağ, gerçek seri/ağ aygıtları. **`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.**
**Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex37_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 31-36 ile aynı — doğru uygulandı, sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (kapının ayırt edici olduğunu gösteren bilinçli hata enjeksiyonu)
  + ayrı commit + `codex37_ilerleme.md` notu. Özelliği gerçekten ekle.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum`,
  sonuç `## Ara tam takım N` başlığıyla. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Yeni komut eklediğinde kılavuz ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga37`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## 0. `stdlib/kripto` eski iskeletlerinin RFC-doğru yapılması (SSH'nin ön koşulu)
Dalga 36 bulguları C36-002/003/006/008: `stdlib/kripto/sifre.kem` `poly1305_blok_birikim` ve `aead_chacha20_poly1305_*`
RFC 8439 ile uyuşmuyor (XOR iskeleti), `stdlib/kripto/anahtar.kem` `hkdf_extract`/`hkdf_expand` RFC 5869 değil, ve
`chacha20_blok` dışarıdan seçili içe aktarılamıyor (T041, `genel` değil). Bu dalgada `stdlib/kripto/` altındaki MEVCUT
dosyaları değiştirme iznin var:
- Poly1305'i RFC 8439 §2.5 ile doğru uygula (130 bit aritmetik; ör. 26 bitlik 5 uzuv), tek seferlik anahtar §2.6, AEAD §2.8
  (çok bloklu ChaCha20, dolgu, uzunluk bloğu, etiket). RFC 8439'un TÜM §2.x vektörleri + konak Python `cryptography`
  `ChaCha20Poly1305` kâhini rastgele girdilerle (1.000 durum, tohumlu). Etiket doğrulaması sabit zamanlı.
- Eski `hkdf_extract`/`hkdf_expand`'i Dalga 36'nın `hkdf_sha256.kem`ine yönlendir (aynı API, RFC 5869 A.1-A.3 vektörleri)
  — iki ayrı HKDF bırakma.
- `chacha20_blok`, `poly1305_*` ve AEAD işlevlerini `genel` yap; SSH ve TLS bunları seçili içe aktarımla kullanacak.
- Mevcut çağıranlar (`test/stdlib/test_kripto.kem`, `test/stdlib/test_kripto_vektor.kem`, `test/ornekler/sifrele_dosya.kem`)
  yeni doğru davranışa göre güncellenir; eski yanlış değerleri sabitleyen test satırları silinir, RFC vektörleri eklenir.
- `make calistir_stdlib_check` ve iki derleyici aynı sonuç. Mutasyon denetimi: Poly1305 taşıma/indirgeme adımını boz → kapı
  kırmızı.

## A. Aktarım katmanı (RFC 4253)
1. Sürüm dizgisi değişimi, ikili paket çerçeveleme (padding, MAC/AEAD), KEXINIT anlaşması (algoritma listeleri, ilk uyan
   seçimi), paket sıra numaraları; bozuk/kısa paket, aşırı uzun paket ve bilinmeyen ileti türü için açık hata.
2. Anahtar değişimi `curve25519-sha256` (RFC 8731) + sunucu ana bilgisayar anahtarı `ssh-ed25519` doğrulaması; anahtar türetme
   (RFC 4253 §7.2); NEWKEYS. Kâhin: paramiko sunucusuyla el sıkışma; yanlış imzalı sunucu anahtarı → bağlantı reddi.
3. Şifreleme `chacha20-poly1305@openssh.com` (OpenSSH PROTOCOL.chacha20poly1305; paket uzunluğu ayrı anahtarla) ve isteğe
   bağlı `aes128-ctr`+`hmac-sha2-256` yalnız Dalga 33 AES'i hazırsa. Yeniden anahtarlama (rekey) belirli bayt/paket sonra.
4. `known_hosts`: ilk bağlantıda parmak izi (SHA256, base64) gösterilip onay istenir; değişmiş anahtar → büyük uyarı + red.
   Dosya kullanıcının KEMGU ev dizininde.

## B. Kimlik doğrulama ve kanal (RFC 4252, 4254)
5. Parola doğrulaması (yankısız giriş) ve `ssh-ed25519` açık anahtar doğrulaması; `ssh-anahtar uret` (OpenSSH özel anahtar
   biçimi, parolasız ve bcrypt-pbkdf'siz V1; açık anahtar `authorized_keys` satırı biçiminde). Yanlış parola/anahtar → red.
6. Oturum kanalı: `pty-req` (TERM=xterm-256color, boyut), `shell`, `exec`, `env`, `window-change` (pencere yeniden
   boyutlanınca), pencere/akış denetimi (window adjust), EOF/CLOSE, çıkış durumu (`exit-status`).
7. Keep-alive (`keepalive@openssh.com` global istek) ve zaman aşımı; bağlantı kopunca anlaşılır ileti.

## C. Kullanıcı yüzü
8. `ssh kullanici@ana_makine[:port]` komutu: Dalga 36 VT terminaliyle tam ekran etkileşim (renk, alternatif ekran, Ctrl
   tuşları, ok tuşları, Türkçe karakterler). Kâhin: OpenSSH `sshd` + ForceCommand test betiği ile terminal boyutu ve tuş
   dizilerinin karşıdan doğru göründüğü; ızgara karşılaştırması.
9. Masaüstünde SSH: terminal penceresinden `ssh`; pencere boyutu değişince `window-change`.
10. `scp`-benzeri dosya aktarımı (`ssh kopyala`): SFTP v3 alt sistemi ile tek dosya al/gönder (OPEN/READ/WRITE/CLOSE/STAT);
    kâhin OpenSSH `sftp-server` (sshd yapılandırmasında `Subsystem sftp internal-sftp` + `ChrootDirectory` OLMADAN yalnız
    `build/` altındaki bir dizinle sınırlı test betiği ile) ya da paramiko SFTP sunucusu; SHA-256 karşılaştırma.

## D. Sağlamlık ve güvenlik
11. Tüm ayrıştırıcılar için uzunluk sınırları; rastgele bozulmuş paketlerle (konakta üretilmiş, tohumlu) 10.000 iletili bulanık
    test — konuk panik etmez, bağlantıyı açık hatayla kapatır.
12. Gizli anahtar malzemesi `sabitsüre<T>` ile; oturum sonunda anahtar tamponları sıfırlanır (bellek dökümüyle QMP kâhini).
13. Sunucu anahtarı değişikliği, algoritma uyuşmazlığı, sürüm uyuşmazlığı için açık ve Türkçe hata iletileri; çıkış kodları.

## E. Gerçek donanım ve ARM
14. `belgeler/Gercek_Donanim_Seri_Dongu.md`'ye "SSH ile Spark'a bağlanma" bölümü: kullanıcı Spark'ta kendi sshd'sini kullanır;
    KEMGU tarafında anahtar üretme ve `authorized_keys`e ekleme adımları (kullanıcı uygular). QEMU'da aynı adımların kapısı.
15. ARM'da SSH istemcisi paritesi (aynı kâhinler).

## F. Performans
16. Aktarım hızı ölçümü (SFTP ile 8 MiB): x86 ve ARM, iki derleyici; darboğaz (şifreleme/ağ/kopya) ölçülerek bulguya.

## G. Teslim
17. Kullanıcı kılavuzu "SSH" bölümü; her örnek bir kapıda.
18. Mutasyon envanteri; iki ardışık tam takım; `codex37_ilerleme.md`, `codex37_bulgular.md`; draft PR.

## Ek havuz
1. `ssh-agent` benzeri: oturum boyunca anahtarı bellekte tutma.
2. Yerel port yönlendirme (`-L`) — yalnız 127.0.0.1 kâhiniyle.
3. `ecdh-sha2-nistp256` + `ecdsa-sha2-nistp256` sunucu anahtarı (birlikte çalışabilirlik).
4. Bağlantı yeniden kurma (bağlantı koparsa tek komutla yeniden bağlan).
