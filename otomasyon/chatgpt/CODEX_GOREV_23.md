# CODEX GÖREVİ 23 — Uzun dalga: takım kararlılığı · kabuk ve araçlar · ağ · depolama sağlamlığı · USB · ARM paritesi

Dalga 1'in kuralları geçerlidir (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5; yeniden oku). Ayrıca:
- Dalga 6'nın gerçek QEMU kâhin kuralı (`CODEX_GOREV_6.md` §0): sahte aygıt modeli kanıt DEĞİLDİR; kanıt QEMU'nun
  bağımsız uygulamasından, Linux araçlarından (`fsck.fat`, `mtools`, `curl`, `python3 -m http.server`) ya da gerçek
  donanım kaydından gelir.
- Dalga 18'in test altyapısı kuralları: `test/calisma_dizini.sh`, `test/kapi_butce.tsv`, `test/kapi_haritasi.tsv`
  (`python3 tools/kapi/kapi_haritasi.py --yaz`), kapı-yüzey haritası (`python3 tools/kapi/yuzey_haritasi.py --yaz`),
  kapı kaydı (`test/olcum/kapi_disarida.tsv`).
- Dalga 22'nin U045 tavanı (`calistir_u045_tavan`): yeni yapı alanına modül DIŞINDAN erişiyorsan alanı `genel` yap;
  taban sayısı ARTAMAZ.

Bu koşum **insansızdır** (`codex exec`): kimse cevap veremez. Soru sorma, onay bekleme, durma.

## ⏱ Çalışma biçimi — bu dalga ÇOK UZUNDUR (24-48 saat normal)
- **Yirmi altı bölüm var; sırayla yapılır, hepsi zorunlu.** Bir bölüm bitince rapor yazıp bekleme; hemen sonrakine geç.
- 60 dakika ilerleme yoksa takılmayı `otomasyon/chatgpt/codex23_bulgular.md`'ye yaz (ne denendi, ne ölçüldü, kök
  adayları), yapılabilen kısmı kapılı bırak, sonraki bölüme geç.
- Her bölümün sonunda: (1) bölümün kapıları + sabotajları, (2) ayrı commit:
  `SURUCU(codex): Dalga 23 bölüm N — ...` / `ALTYAPI(codex): ...` / `KABUK(codex): ...`,
  (3) `otomasyon/chatgpt/codex23_ilerleme.md`'ye kısa not (yapılan, ölçümler, sabotaj çıktıları, süre).
- **Her 5 bölümde bir (5, 10, 15, 20, 25) ara tam takım:** önce `ls -d build/*.?????? build/kemgu-py.*` artıklarını
  sil, sonra `make -k -j10 --output-sync=target test_tumu_olcum`. Kırmızı varsa sonraki bölüme geçmeden kökünü bul.
  "Yük altında aralıklı" diyorsan kapıyı TEK BAŞINA en az 3 kez koş ve sonuçları yaz.
- **Her sabotajı gerçekten uygula ve çıktısını yaz.** Sessiz sabotajda önce sabotajın uygulandığını (`grep -c`), sonra
  korpusu/kâhini şüpheli say. Sabotajdan sonra ilgili `.o`/ikili `rm -f`. CLAUDE.md "ÖLÇÜM ARACI KONTROL LİSTESİ"ni oku.
- Her yeni özellik: POZİTİF şekil + NEGATİF şekil + sabotaj. Yalnız negatif şekil "her şeyi reddet" sabotajını geçirir.
- İki derleyici kuralı: kullanıcı programları ve çekirdek hem C (`build/kemgu`) hem self-host (`build/codegen`) ile
  derlenip aynı sonucu vermeli (mevcut kapıların yaptığı gibi).
- **Bölüm 26 bitince erken bitirdiysen DURMA:** "Ek havuz" bölümündeki işlere sırayla devam et.
- Draft PR'ı yalnız en sonda aç: `gh pr create --draft --base main`. **Auto-merge AÇMA, `gh pr ready` YAPMA**, zorla
  gönderme. PR gövdesine bölüm bölüm ölçümleri koy.

**Kapsam DIŞI (dokunma):**
- **Derleyici**: `src/`, `selfhost/`, `stdlib/`, `runtime/kdl_runtime*.c` (kullanman serbest, değiştirmen değil).
  Derleyici kusuru bulursan `codex23_bulgular.md`'ye **C23-xxx** olarak yaz (en küçük tekrar üretimi + C/self çıktısı),
  etrafından dolan. Claude onarır.
- Derleyici fikstürleri: `test/moduller/`, `test/cg_korpus/`, `test/check_korpus/`, `test/parse_korpus/`, `test/lex_korpus/`.
- `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, `donanim/tani` dalı.
- Fiziksel makine, root/sudo, iç diske yazma. **Ağ yalnız QEMU slirp/hostfwd + 127.0.0.1'deki yerel sunucular**;
  internete çıkan, gerçek ağı tarayan ya da dış sunucuya bağlanan test YOK.

---

## 0. Başlangıç durumu (Claude ölçtü — yine de kendin doğrula)
- Makine: DGX Spark (ARM64, 20 CPU), QEMU 8.2.2; x86 konukları TCG (yavaş), ARM konukları KVM.
  Worktree KISA yolda (QMP soketi 108 bayt `sun_path`). Temiz ağaçta önce `make -j10`.
- Tam takım ~21 dk, 240 kapı, yeşil (Dalga 22 + D-922 sonrası).
- x86 kabuk komutları (`test/ornekler/kem_os_x86_kabuk.kem`): acpi ag(arayuzler/arp/dhcp/durum/tcp/baglantilar/ntp)
  bagla bellek boru calistir cat cd cozumle cp diskler donanim dosyalar duzenle echo goster hesapla indir islemci kopyala
  log ls mkdir mv nc paket ping ps pwd rmdir saat sil sina sonlandir sunucu sync tasi tftp temizle usb yaz yardim
  yenidenbaslat kapat. Kullanıcı programları `test/kullanici/*.kem` (agakim, bul, dosyalar, duzenle, indir, kedi, nc,
  paket, ping, say, sunucu, tftp, …). Tab tamamlama ve kalıcı geçmiş Dalga 21'de eklendi.
- TCP verimi TCG altında ~1,1 MiB/s (`calistir_bm_x86_tcp_verim_*`, 64 MiB ~58 sn).
- Çekirdek ayırıcısı D-918: en-uygun + bölme. Tembel bölge bloğu `calistir_bm_x86_kabuk_tahliye`'yi büyütüyor
  (150 turda +5, 300 turda +7 blok); bölme/birleştirme değiştirmedi → kök parçalanma DEĞİL, bilinmiyor.

---

## A. Takım kararlılığı ve hızı (önce — dalga boyunca takımı defalarca koşacaksın)

### Bölüm 1 — Yük altında aralıklı kapı taraması (G47'nin genellemesi)
Dalga 22'nin 18 işçili yük üreticisini kullan. Ağ, USB, SMP, zaman ölçen ve QMP kullanan QEMU kapılarını yük altında
3'er kez koş (önce bütçeyi hesapla; toplam ≤ 4 saat — en riskli sınıflardan başla). Her aralıklı kapı için kökü bul:
olay yerine zamanlamaya dayanan kâhin → olaya bağla; gerçek sürücü yarışı → sürücüde onar. İddiayı GEVŞETME.
Önce/sonra kırmızı sayısını tablo olarak yaz.

### Bölüm 2 — Takım süresi
`test_tumu_olcum`'un en yavaş 15 kapısını incele. Doğruluk iddialarını gevşetmeden süreyi düşür: ortak imaj/önbellek,
bölünebilir kapıyı bölme, gereksiz yeniden derleme. Hedef duvar saati ≤ 16 dk. Önce/sonra 3'er ölçüm.

### Bölüm 3 — Kapı kayıt ve bütçe tutarlılığı
Bütçesi olmayan kapılara ölçülmüş bütçe ekle (`test/kapi_butce.tsv`); bütçe aşımında kırmızı olan bir denetimin var
olduğunu doğrula (yoksa ekle). Sabotaj: bir kapıyı yapay yavaşlat → kırmızı.

## B. Kabuk ve kullanıcı alanı (günlük kullanım)

### Bölüm 4 — Yönlendirme
`komut > dosya`, `komut >> dosya`, `komut < dosya` ve çoklu boru `a | b | c`. Önce bugün ne olduğunu ölç. Hata
durumları: olmayan dosya, salt okunur ESP'ye yazma (reddedilmeli), boru ortasında hata. QEMU kapısı + kâhin.

### Bölüm 5 — Betikler, `$?` ve ortam değişkenleri
`calistir betik.ks` (satır satır, `#` yorum, ilk hatada durma seçeneği), `$?` son çıkış kodu, `ayarla AD=deger` /
`$AD` genişletme, `ortam` listeleme. Kalıcı `/ev/.kabukrc` açılışta okunur (yoksa sessiz).

### Bölüm 6 — Metin araçları
`wc`, `head -n`, `tail -n`, `sort`, `uniq`, `grep` (desen için `stdlib/regex.kem` — Thompson NFA, kullan), `diff`
(satır bazlı, basit LCS). Her biri boru/yönlendirmeyle çalışmalı; Türkçe UTF-8 içerikle sınanmalı. Kâhin: aynı girdiyi
konakta GNU araçlarıyla işle, çıktıyı karşılaştır (desteklenen alt küme için).

### Bölüm 7 — Dosya araçları
`find` (ad deseni), `cp -r`, `rm -r` (yalnız önyükleme diskinde ve RAM'de; başka disklere ASLA), `df` (boş/dolu küme),
`du`. Negatif: kök silme, ESP'de yazma.

### Bölüm 8 — `duzenle` iyileştirmeleri
Arama (ileri/geri), satıra git, tek seviye geri al, kaydetmeden çıkış uyarısı. Klavye olayları QMP ile enjekte edilerek
sınanır; dosya içeriği konakta doğrulanır.

### Bölüm 9 — İş denetimi
`komut &` arka plan, `isler`, `sonlandir %N`, ön plana alma. Arka plan çıktısı istemi bozmamalı.

### Bölüm 10 — FAT32 uzun dosya adları (Türkçe)
LFN girişlerini (UTF-16) yazma ve okuma; `çalışma_günlüğü.txt` gibi adlar. Kâhin: `mtools`/`fsck.fat` ve Linux
`mount -o loop` yerine `mdir -i` (root gerekmez). Kısa ad (8.3) çakışması ve sayısal kuyruk (`~1`).

## C. Ağ (yalnız yerel)

### Bölüm 11 — HTTP/1.1 istemcisi
`indir`: `Content-Length`, `Transfer-Encoding: chunked`, 301/302 yönlendirme (en çok 5), zaman aşımı, büyük dosya.
Kâhin: konakta `python3 -m http.server` ve chunked veren küçük Python sunucusu (127.0.0.1 + slirp); SHA-256 karşılaştır.

### Bölüm 12 — HTTP sunucusu
Kabuktan `sunucu http /ev` statik dosya sunar; konaktan hostfwd ile `curl` alır. Dizin listesi, 404, büyük dosya.

### Bölüm 13 — TCP verimi
TCG altında 1,1 MiB/s'nin nereye gittiğini PROFİLLE (konuk içi sayaçlar, QEMU tarafı). e1000/virtio-net toplu
TX/RX, tampon kopyaları, pencere ölçekleme. Ölçülebilir artış; doğruluk ve kayıp/yeniden iletim kapıları aynen yeşil.

### Bölüm 14 — DNS ve ağ sağlamlığı
DNS önbelleği (TTL), zaman aşımı ve yeniden deneme, bozuk yanıt; IPv4 parça yeniden birleştirme sınırları (varsa;
yoksa güvenli reddet). Bozuk paket fuzz'ı (konaktan ham çerçeve enjeksiyonu) çekirdeği düşürmemeli.

## D. Depolama sağlamlığı

### Bölüm 15 — Güç kesintisi
Yazma sırasında rastgele noktada QEMU'yu öldür (en az 20 deneme, tohumlu); yeniden açılışta FAT32 `fsck.fat` temiz ya
da kabuğun onarımıyla temiz. Kaybolan son yazma kabul; bozulmuş dizin KABUL DEĞİL.

### Bölüm 16 — Büyük dosya ve çok aygıt
64 MiB dosya yaz/oku (AHCI, NVMe, USB depo), SHA-256 doğrula, süreleri kaydet. Aynı anda iki diskte işlem.

## E. USB ve ekran

### Bölüm 17 — Sıcak tak/çıkar
QMP `device_add`/`device_del` ile klavye, fare, depo; çıkarılan depoda açık dosya → hata, çökme yok; yeniden takınca bağla.

### Bölüm 18 — Hub topolojileri
Hub arkasında 4 aygıt, hub içinde hub (2 seviye), hub'dan aygıt çıkarma. `calistir_x86_usb_matris`'i genişlet.

### Bölüm 19 — GOP biçimleri ve konsol
QEMU'da farklı çözünürlükler ve piksel biçimleri (RGB/BGR); konsol geri kaydırma tamponu (Shift+PgUp), renkli
hata satırları. Ekran görüntüsü kâhini (QMP `screendump`) ile doğrula.

## F. Bellek

### Bölüm 20 — Tembel bölge bloğunun büyüme kökü (ÖLÇÜM)
`runtime/kem_heap.kem` `kdl_bolge_olustur`'u tembel yaptığında (bkz. D-912/D-918 notları, kaynak yorumu)
`calistir_bm_x86_kabuk_tahliye` neden büyüyor? Çekirdeğe geçici sayaçlar koy (bölge oluştur/serbest, blok al/ver,
tahliye sayısı, eşik) ve 150/300 tur karşılaştır. Kökü bul ve yaz. Onarım `runtime/kem_heap.kem`/`kem_tahliye.kem`
içinde mümkünse uygula — ama YALNIZ 12 heap kapısı (`kabuk_tahliye`, `tahliye`, `heap_uzat`, `smp_bellek`,
`tcp_verim_c_*`, `tcp_secenek`, `tcp_kayip`, `e1000`, `nic_matris`, `kabuk`, `ag_arac`) ve `acilis_suresi` yeşil ve
heap tavanı ARTMIYORSA. Değilse yalnız kök raporu.

## G. ARM paritesi

### Bölüm 21 — x86 kabuk özelliklerinin ARM envanteri
ARM `kem_os` kabuğunda Bölüm 4-10'un hangileri çalışıyor? Envanter tablosu.

### Bölüm 22 — Ortak sürücülerle ARM'a taşıma
Envanterdeki eksikleri ortak kodla ARM'a taşı; ARM QEMU kapıları (KVM) ekle.

## H. Belgeler ve teslim

### Bölüm 23 — Kullanıcı kılavuzu
`belgeler/KEMGU_OS_Kullanici_Kilavuzu.md`: komutlar, yönlendirme, betik, ağ, dosya sistemi, örnek oturum.
Kılavuzdaki her örnek bir kapıda gerçekten koşulmalı (belge-kapı eşlemesi).

### Bölüm 24 — Sabotaj envanteri
Bu dalgada eklenen her kapı için uygulanan sabotaj ve çıktısı tek tabloda.

### Bölüm 25 — Regresyon
İki ardışık tam takım + yük altında Bölüm 1 taraması tekrar. Süreleri kaydet.

### Bölüm 26 — Teslim
`codex23_ilerleme.md` son hali, `codex23_bulgular.md` (C23-xxx derleyici bulguları dahil), draft PR.

## Ek havuz (26 bölüm bitince sırayla)
1. `paket` aracı: yerel depo dizininden kurulum/kaldırma/listeleme, bütünlük (SHA-256).
2. `saat`/NTP: yerel NTP sunucusuyla (konakta Python) saat eşitleme ve RTC'ye yazma.
3. Çok çekirdekli kullanıcı süreçleri: aynı anda N süreç, adil zamanlama ölçümü.
4. Kabuk: komut geçmişinde arama (Ctrl+R), satır düzenleme (Ctrl+A/E/K).
5. Açılış süresi: `calistir_bm_x86_acilis_suresi` self-host medyanını düşür (sınır 650 ms).
