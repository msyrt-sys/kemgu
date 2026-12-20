# CODEX GÖREVİ 69 — Drone yardımcı bilgisayarı temelleri: MAVLink v2 + seri telsiz üzerinden Gizli Hat

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 66 (Gizli Hat:
`belgeler/Gizli_Hat.md`, `drivers/kripto/chacha20_poly1305.kem`, OTP defteri), Dalga 67 (Pi: UART1–5 seçimi).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Kullanıcının uzun
vadeli hedefi: Raspberry Pi üzerinde KEMGU'nun bir hobi drone'unda **yardımcı bilgisayar** olması — uçuş denetleyicisi
(PX4/ArduPilot, ayrı kart) ile seri port üzerinden MAVLink konuşur, yer istasyonuna giden telsiz bağlantısını Gizli Hat
ile şifreler (kuantuma dayanıklı: OTP defteri ya da PSK). Bu dalga UÇUŞ KONTROLÜ YAZMAZ ve motor/aktüatör komutu
ÜRETMEZ; yalnız telemetri/komut ilişkisinin taşınması, doğrulanması ve şifrelenmesi. Güvenlik ilkesi: şifreli bağlantı
koparsa ya da doğrulama başarısız olursa yardımcı bilgisayar hiçbir komutu uçuş denetleyicisine İLETMEZ (fail-closed) ve
durumu raporlar; uçuş denetleyicisinin kendi güvenli kip (failsafe) davranışına karışmaz.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 69 dakikada ilerlemezse `codex69_bulgular.md`'ye kısa not yazıp geç.
Gerçek cihaz YOK: uçuş denetleyicisi Python benzetici (MAVLink üretir/tüketir), telsiz QEMU seri soketi + kayıp/bozulma
enjeksiyonu. İndirme YOK (pymavlink vb. kurulmaz; MAVLink ortak mesaj tanımları belgeden elle, CRC_EXTRA değerleriyle).

**DALGA TABANI:** Bu dal dalga 66 dalının (`2789842d223f40f008235d4c8b96ed6a6a85c40d`, Gizli Hat) üstünde başlar; dalga 66 PR'ı main'e henüz girmemiş
olabilir — beklenen durum. **Dalga 68 AYNI ANDA ayrı bir Codex oturumunda çalışıyor** (paralel): onun alanına DOKUNMA —
kabuk `kur`/`cokme`/`sistem durum` komutları, `drivers/disk/**` kurulum ve çökme günlüğü kodu, DHCP/TCP/DNS
(`drivers/ag/dhcp*`, `drivers/ag/tcp*`, `drivers/ag/dns*`), gözetim zamanlayıcısı. Kabuk dosyalarında değişikliği küçük ve
yerel tut (yeni komutları ayrı işlevlere koy). Tam takımlar Spark'ta kilitle sıraya girer; bekleme normaldir. Teslimden
(son tam takımdan) önce `git merge origin/main`; rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_69/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex69_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-66 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex69_bulgular.md`'ye **C69-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex69_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga69` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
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
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga69`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. MAVLink v2
1. Çerçeve çözümleyici/üretici (`drivers/mavlink/`): STX 0xFD, uyumsuz/uyumlu bayraklar, sıra, sistem/bileşen kimliği,
   24 bit mesaj kimliği, yük kırpma (sondaki sıfırlar), X.25 CRC + CRC_EXTRA; bozuk/yarım çerçeve, yeniden eşitleme.
2. Mesaj alt kümesi: HEARTBEAT, SYS_STATUS, ATTITUDE, GLOBAL_POSITION_INT, GPS_RAW_INT, BATTERY_STATUS, STATUSTEXT,
   COMMAND_LONG/COMMAND_ACK, PARAM_REQUEST_LIST/PARAM_VALUE. Her biri için örnek baytlarla (elle hesaplanmış CRC) test.
3. MAVLink v2 imzası (SHA-256 tabanlı 48 bit imza, bağlantı kimliği, zaman damgası, tekrar penceresi) — doğrulama ve
   üretim; imzasız/yanlış imzalı komut reddi.

## B. Seri telsiz üzerinden Gizli Hat
4. Gizli Hat'ın UART çerçevelemesi (COBS ya da SLIP + uzunluk + Gizli Hat AEAD/OTP çerçevesi), düşük bant genişliği
   (57600 bps) için ileti başına ek yük tablosu; kayıp, bit hatası, yeniden sıralama, çoğaltma enjeksiyonu kâhini.
5. Köprü: `mavlink kopru <uçuş-uart> <telsiz-uart> --kip otp|psk`: uçuş denetleyicisinden gelen MAVLink → şifreli telsiz;
   telsizden gelen komut → doğrulama → uçuş denetleyicisine. Doğrulanamayan/tekrar/sıra dışı → İLETİLMEZ, sayılır.
6. Bağlantı kaybı: N sn doğrulanmış çerçeve yoksa `GIZLI_HAT KOPUK` durumu, komut iletimi durur, telemetri tamponu
   sınırlı (en yeni öncelikli); bağlantı dönünce yeniden eşitleme.
7. Yer istasyonu tarafı: `mavlink izle` (telemetri özeti: tutum, konum, batarya, durum metni), `mavlink komut <id> ...`
   (yalnız izin listesindeki COMMAND_LONG'lar: örn. ARM/DISARM DEĞİL — yalnız istek-yanıt sınaması için zararsız komutlar,
   ör. REQUEST_MESSAGE, parametre okuma).

**→ 7. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## C. Sınama
8. Python uçuş denetleyicisi benzeticisi (`tests/drivers/mavlink/ucus_benzetici.py`): HEARTBEAT 1 Hz, ATTITUDE 10 Hz,
   COMMAND_ACK yanıtları; QEMU x86 KEMGU (yer istasyonu) ↔ QEMU ARM64 KEMGU (yardımcı bilgisayar) ↔ benzetici zinciri.
9. Kâhinler: uçtan uca telemetri bayt-bayt; telsizde %5 kayıp + bit hatası altında doğrulanmış teslim oranı ve hiç
   doğrulanmamış komutun iletilmemesi; OTP defteri tükenince güvenli kapanma; sabotajlar (doğrulama atlanırsa kırmızı).
10. `belgeler/KEMGU_Drone_Baglantisi.md`: mimari, tehdit modeli (telsiz dinleme/enjeksiyon/tekrar; uç cihaz ele geçirme
    kapsam dışı), Pi Zero 2 W / Pi 3 / Pi 4 UART seçimi, uçuş öncesi defter yükleme prosedürü, YASAL NOT (SHGM kuralları,
    ilk denemeler pervanesiz/bağlı).

## D. Teslim
11. `git merge origin/main` → `## Son tam takım` (yeşil); `codex69_ilerleme.md`, `codex69_bulgular.md`; draft PR.

## Ek havuz
1. MAVLink yönlendirme (birden çok bileşen), GCS olarak birden çok araç kimliği.
2. Telemetri kaydı (uçuş günlüğü) OTP ile şifreli dosyaya.
