# CODEX GÖREVİ 41 — Masaüstü hedefi 4. adım: diske kurulum, kalıcılık, imzalı güncelleme, uzun koşum

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`: tam takım için `make test_tumu_hizli` iki makineyi kullanır; yerel ayar Spark'ta
`~/.config/kemgu/kosucu`), D7c2 (D-926: yapı alanları varsayılan gizli; dışarıdan erişilen alanı `genel` yap).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef, seri konsollu
bir x86_64 UEFI mini PC'de günlük kullanılabilir masaüstü. Dalga 36 seri konsol döngüsü + donanım raporu + terminal, Dalga 37
SSH istemcisi, Dalga 39 TLS 1.3 + HTTPS getirdi. Bugün sistem USB bellekten açılıyor ve her açılış sıfırdan başlıyor.
Bu dalga sistemi **kalıcı** yapar: iç diske kurulur, ayarları ve dosyaları korur, kendini güvenle günceller ve saatlerce
açık kalabildiği ölçülür. Fiziksel makine henüz yok: her şey QEMU q35 + OVMF + NVMe/AHCI/USB üzerinde, iki derleyicide.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `stdlib/kripto/` (yalnız yeni dosya; mevcut dosyada yalnız
bulguya yazılmış açık bir kusur düzeltmesi). Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/` diğer dizinleri,
`runtime/kdl_runtime*.c` — kusuru `codex41_bulgular.md`'ye **C41-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri (`test/moduller`, `test/cg_korpus`, `test/check_korpus`, `test/parse_korpus`, `test/lex_korpus`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek seri/ağ aygıtları, gerçek diskler.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA** (bellek yöneticisi Claude'un alanı; E. bölümde yalnız
ölç ve bulguya yaz). **Derleme belleği:** `calistir_derleme_olcum` tavanlarını YÜKSELTME. Tüm disk işlemleri yalnız
`build/` altındaki imaj dosyalarında; konağın hiçbir blok aygıtına (`/dev/sd*`, `/dev/nvme*`) erişilmez.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse ya da araç tarafından engellenirse
`codex41_bulgular.md`'ye kısa not yazıp sonrakine geç.

## Çalışma biçimi (Dalga 31-40 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi (kapının ayırt edici olduğunu gösteren bilinçli hata
  enjeksiyonu) + ayrı commit + `docs/drivers/codex41_ilerleme.md` notu. Özelliği gerçekten ekle.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_hizli`
  (koşucu erişilemezse yerel takıma düşer, raporda yazar); sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme.
  Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Yeni komut eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga41`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Diske kurulum
1. `kur` komutu: USB'den açılmış sistem, seçilen iç diske (NVMe ya da AHCI) GPT + ESP (FAT32) + sistem bölümü + veri
   bölümü yazar. Hedef diskte veri varsa açık onay ister (`kur --onayla nvme0`); USB'nin kendisine ya da açılış diskine
   kurulumu reddeder. Kapı: boş NVMe imajına kurulum, ardından USB'siz yeniden açılış, kabuğa ulaşma.
2. Kurulum sağlamlığı: kurulum ortasında güç kesintisi (QEMU `quit` ile farklı noktalarda) — yarım kurulum açılabilir bir
   sistem bırakmaz ama mevcut verilere de zarar vermez; yeniden `kur` başarıyla tamamlar. Hedefe sığmayan disk, salt
   okunur disk ve bozuk GPT için açık Türkçe hata.
3. Firmware açılış girdisi: ESP'de `\EFI\BOOT\BOOTX64.EFI` ve `\EFI\KEMGU\` düzeni; OVMF NVRAM ile açılış sırası
   (yalnız QEMU `OVMF_VARS` kopyasında). USB takılıyken ve çıkarılmışken doğru diskten açılış.

## B. Kalıcılık
4. Kalıcı ayarlar: klavye düzeni, saat dilimi, ağ (DHCP/sabit IP, DNS), ekran çözünürlüğü, SSH `known_hosts`, TLS güven
   deposu eklemeleri veri bölümünde (`/ayarlar/`), metin biçiminde, belgelenmiş; bozuk ayar dosyası açılışı kırmaz
   (varsayılana düşer, uyarır).
5. Kullanıcı dosyaları: `/ev` veri bölümünde; yeniden açılışta korunur. Kapı: dosya yaz → kapat → aç → SHA-256 aynı.
6. Güç kesintisine dayanıklılık: FAT32 kirli biti + iki FAT kopyası tutarlılığı; yazma ortasında kesinti sonrası açılışta
   otomatik denetim ve onarım (yalnız tutarsız kümeler; sağlam veriye dokunmaz). 100 tohumlu kesinti noktası, hiçbiri
   açılmayan sistem ya da sessiz veri bozulması üretmez (bozulan dosya açıkça raporlanır).
7. `ayarlar` komutu ve masaüstünde basit ayarlar penceresi (metin listesi + düzenleme); değişiklik hemen ve yeniden
   açılışta geçerli.

## C. İmzalı sistem güncellemesi
8. Güncelleme paketi biçimi: sürüm, hedef mimari, bölüm imajı, SHA-256 ve Ed25519 imzası (Dalga 36 Ed25519). Yayıncı
   anahtarı imajda gömülü; test anahtarı `build/` altında üretilir.
9. `guncelle https://...` (Dalga 39 HTTPS): indir → imzayı ve özeti doğrula → boş B bölümüne yaz → bir sonraki açılışı
   B'ye ayarla. İmza/özet hatasında hiçbir şey yazılmaz. Sürüm geri alma (eski sürüm) reddedilir.
10. A/B geri dönüş: yeni sürüm açılışta "sağlıklı" işaretini koymadan çökerse ya da 3 açılış denemesinde kabuğa
    ulaşamazsa otomatik olarak eski bölüme döner. Kapı: kasıtlı bozuk (ama imzalı) imajla geri dönüş.

## D. Masaüstü kullanılabilirliği
11. Oturum geri yükleme: kapanışta açık pencereler/terminal dizinleri kaydedilir, açılışta isteğe bağlı geri yüklenir.
12. Sistem durumu çubuğu: saat, ağ durumu, disk doluluğu, bellek kullanımı; uzun koşumda doğruluğu kâhinle.
13. `kapat` / `yeniden_baslat`: açık dosyaları güvenle kapatır, FAT kirli bitini temizler, ACPI S5.

## E. Uzun koşum (ÖLÇÜM — bellek yöneticisine dokunmadan)
14. Hızlandırılmış uzun koşum kâhini: QEMU'da 10.000 kabuk komutu, 200 SSH oturum açma/kapama (yerel test sunucusu),
    500 HTTPS indirme, 1 GB dosya okuma; bellek kullanımı örneklenir. Sabit kalmıyorsa sızıntının kaynağını
    (hangi yol, tur başına bayt) ölç ve `codex41_bulgular.md`'ye **C41-xxx** olarak yaz; bellek yöneticisini değiştirme.
    Sürücü/kabuk tarafında ölçülmüş, kendi kodundaki bir sızıntıyı düzeltebilirsin.
15. 6 saatlik gerçek zamanlı boşta + aralıklı kullanım koşumu (`make` hedefi, tam takıma GİRMEZ); sonuç tablosu.

## F. Teslim
16. Kullanıcı kılavuzu: "Diske kurulum", "Ayarlar", "Güncelleme" bölümleri; her örnek bir kapıda.
17. Mutasyon envanteri; iki ardışık yeşil tam takım; `codex41_ilerleme.md`, `codex41_bulgular.md`; draft PR.

## Ek havuz
1. Kurulumda veri bölümünü şifreleme seçeneği (ChaCha20-Poly1305, paroladan Argon2 YOK → PBKDF2-HMAC-SHA256).
2. Ağdan kurulum: TFTP/HTTP ile açılmış sistemden diske kurulum.
3. Güncelleme kanalı bilgisi ve `guncelle --denetle` (indirmeden sürüm karşılaştırma).
4. Yedekle/geri yükle: `/ev` ve `/ayarlar` tek bir imzasız arşiv dosyasına (USB'ye).
