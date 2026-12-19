# CODEX GÖREVİ 65 — G6 ses çalma (HDA akış + ALC897), seri konsol kabuğu, Okuyucu T6

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 63
(`belgeler/HDA_cAVS.md`, `docs/drivers/g6_dalga63_sinama.md`), Dalga 64 (takım hızı; profil aracı ve önbellek kuralları).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Claude 19.12'de
dalga 63'ün HDA işini GERÇEK G6'da (HP EliteDesk 800 G6, klavyesiz, yalnız AMT SOL seri konsolu) doğruladı:
`HDA_ADIM 1–7` geçti, `CRST STATESTS 5`, `HDA_ADRES 0 yanıt 10ec0897` (ALC897), `HDA_ADRES 2 yanıt 8086280b` (Intel HDMI),
`HDA_CODEC 0 283904151 1`, `HDA_CIKIS 20 12 2`, BAR0 0x4000100000 ve BAR4 0x4000000000 "yüksek eşlendi UC".
Ayrıca G6 artık klavyesiz açılıyor: klavye ve 8042 yokken `KABUK UYARI klavye yok; seri konsol girdisi` (Claude'un
`g6-acpi-atla` dalı; main'e henüz girmedi — bu davranışa BAĞIMLI olma, yalnız seri kabuk tarafını geliştir).
Ses GERÇEKTEN çalındı mı ölçülmedi: çıkış akışı (SDnCTL/BDL) ve ALC897 pin/EAPD/amfi ayarı gerçek donanımda hiç sınanmadı.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 65 dakikada ilerlemezse `codex65_bulgular.md`'ye kısa not yazıp geç.

**DALGA TABANI:** Bu dal, dalga 64 dalının (`169d58529aea1648dff8715a6984f7c1c8ef925a`) üstünde başlar; dalga 64 PR'ı henüz main'e birleşmemiş olabilir —
bu BEKLENEN durumdur (dalgalar üst üste bindiriliyor). Teslimden (son tam takımdan) önce `git merge origin/main` yap;
rebase YOK.

**DOKUNMA (Claude G6 üzerinde çalışıyor, çakışır):** `drivers/usb/**`, `drivers/ag/i219.kem`, `tests/drivers/ag/i219*`,
`runtime/mimari/x86_65/kem_acpi_uefi.kem`, `test/ornekler/kem_os_x86_blok_ortak.kem`; `test/ornekler/kem_os_x86_kabuk.kem`
içinde USB klavye döngüsü (`bh_gonder(x,xb,indeks,0)` çağrısının olduğu blok), `kb_usb_bozuk` ve `ag_i219_*` işlevleri.
Bulgu varsa yalnız `codex65_bulgular.md`'ye yaz.
**İNDİRME YOK:** dış test korpusu ve font İNDİRİLMEZ; depodaki mevcut yazı tipi kullanılır. Ağ sınamaları yalnız 127.0.0.1
üzerindeki yerel test sunucularıyla; gerçek internete bağlanma YOK.

**Kâhin kuralı:** Görsel özellikler QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı kurallardan
ÜRETİLEREK doğrulanır. Disk/ESP içerikleri konakta imaj okunarak, ağ davranışı 127.0.0.1 üzerinde dinleyen yerel test
sunucularıyla doğrulanır. İki derleyici aynı sonuç.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`, `otomasyon/chatgpt/**`, `Makefile`,
`test/kapi_haritasi.tsv`. **Bu KAPSAM satırı `AGENTS.md` "İzin verilen alanlar" listesinin YERİNE GEÇER (kullanıcı onaylı;
Dalga 31-64 aynı kapsamla birleştirildi). PR kapsam denetimini bu satıra göre yap ve draft PR'ı aç.** Kapsam DIŞI: derleyici
(`src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` — kusuru `codex65_bulgular.md`'ye **C65-xxx**, en küçük tekrar
üretimi + C/self çıktısı), derleyici fikstürleri (`test/check_korpus`, `test/cg_korpus`, `test/moduller`), `LOOP.md`,
`DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar, kullanıcının `~/.ssh`'i.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum`
tavanlarını YÜKSELTME. SSH anahtar/kimlik dosyalarıyla ilgili işlere ve SSH kimliği üreten eski sürücü hedeflerine
(Intel e1000e/igb, RTL8139, `dalga45-bellek-kisa`, `dalga46-kabuk-yuk`) GİRME. Makine kodu dökümü (objdump, onaltılık
döküm) çıktısını oturuma yapıştırma; gerekiyorsa `build/` altına dosyaya yaz ve yalnız özetini kullan.

## Çalışma biçimi — YENİ TAKIM KURALI (kullanıcı onaylı, 19.12; önceki dalgaların "her 5 bölümde tam takım"ının YERİNE)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex65_ilerleme.md` notu.
- **Bölümler arası doğrulama = SEÇİCİ, tam takım DEĞİL:** her bölüm commit'inden sonra
  `make test_secili TABAN=<bir önceki bölümün son commit'i>` + bölümün kendi kapıları (`make -f tests/drivers/Makefile.drivers
  test-dalga65` vb.). Seçici "eşlenmeyen dosya" yüzünden `test_tumu` seçerse tam takım KOŞMA: yeni dosyaları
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
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga65`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. HDA çıkış akışı (QEMU `intel-hda` + `hda-output`, ses dosyasına yakalama ile kâhin)
1. Çıkış akışı (SDn): BDL kurulumu, LVI/CBL, akış biçimi (48 kHz/16 bit/2 kanal + 44,1 kHz), SDnCTL RUN/IOCE, LPIB
   ilerlemesi; durdurma ve sıfırlama sırası (dalga 63 `hda_halkalari_durdur` ile tutarlı). Kâhin: QEMU `-audiodev wav`
   ile yakalanan WAV'ın örnekleri gönderilen tamponla bit-bit aynı (başlangıç gecikmesi hizalanarak).
2. Kesme ile tampon besleme (IOC) ve yoklamalı geri dönüş; akış alt-taşma (underrun) tanısı `HDA_AKIS` satırları.
3. Kodek yolu: AFG güç (D0), DAC → karıştırıcı → pin yolu keşfi (bağlantı listesi), çıkış pin widget'ı etkinleştirme,
   **EAPD** (ALC897 hattı/kulaklık amfisi), amfi kazanç/sessiz (mute) ayarı, varsayılan ses seviyesi. Pin yapılandırma
   varsayılanlarından (Pin Complex Config Default) hattı/kulaklık/hoparlör seçimi. Realtek'e özgü işlem (vendor verb,
   coef) yalnız belgelenmiş olanlar + kaynakta açıklaması.
4. Kabuk komutları: `ses cal <wav>` (RIFF/WAVE PCM 16 bit doğrulama, desteklenmeyen biçimde açık hata), `ses dur`,
   `ses seviye <0-100>`, `ses ton <hz> <ms>` (dosyasız sınama tonu), `ses rapor` yeni alanlar (pin, EAPD, akış durumu).
5. Hata yolları: kodek yanıtsız (zaman aşımı), BDL adresi 4 GiB üstü (64 bit DMA bayrağı), akış başlamazsa (LPIB sabit)
   açık tanı; hiçbiri panik/donma değil.

## B. Seri konsol kabuğu (klavyesiz G6'nın tek girdi yolu)
6. Seri girdi satır düzenleme: geri silme (0x08/0x7f), Ctrl-C (komutu iptal), Ctrl-U, ok tuşları (ANSI CSI) ile geçmiş,
   sekme tamamlama — VGA/ekran kabuğuyla aynı davranış; kâhin seri soketten bayt gönderir.
7. Uzun çıktıda seri akış: satır sonu `\r\n`, çok uzun satırlar, 115200'de kayıp olmadan 64 KiB çıktı (kâhin bayt sayar).
8. `donanim rapor`/`ses rapor` çıktısının seriye eksiksiz gitmesi (ekrandan bağımsız).

## C. G6 sınama paketi
9. `docs/drivers/g6_dalga65_sinama.md`: Claude'un SOL'dan koşacağı adımlar — `ses ton 1000 500`, `ses cal` (USB
   belleğe konacak kısa WAV), beklenen `HDA_AKIS` satırları, hangi değer neyi kanıtlar; dinleme yoksa LPIB ilerlemesi
   ve IOC sayısı ile "akış gerçekten aktı" kanıtı.
10. `tools/g6/sol_komut.py`: SOL FIFO'ya (`~/.sol_fifo` yolu ARGÜMAN olarak verilir, varsayılan yok) komut yazıp
    günlükten beklenen satırı bekleyen yardımcı; birim testi sahte FIFO/dosya ile. Gerçek cihaza BAĞLANMAZ.

**→ 10. bölümden sonra: `## Ara tam takım 10` (bu dalganın TEK ara tam takımı).**

## D. Okuyucu T6
11. CSS: `display:flex` (tek eksen, wrap yok), `position:relative/absolute` temel, `overflow:hidden/auto` kaydırma.
12. Formlar: `<input type=text/checkbox/radio>`, `<select>`, `<button>`, GET form gönderimi (URL kodlama); POST yok.
13. Erişilebilirlik: sekme sırası, odak halkası, yalnız klavye ile gezinme; piksel kâhinleri.

## E. Teslim
14. `belgeler/HDA_cAVS.md` (akış + kodek yolu bölümü), `belgeler/Tarayici_T6.md`; `git merge origin/main` →
    `## Son tam takım` (yeşil); `codex65_ilerleme.md`, `codex65_bulgular.md`; draft PR.

## Ek havuz
1. HDMI ses (Intel HDMI kodeği adres 2): ELD okuma ve `ses rapor`da monitör adı; akış yönlendirme yalnız tasarım notu.
2. Kayıt (giriş) akışı: mikrofon pinine ADC yolu, QEMU `hda-duplex` ile kâhin.
