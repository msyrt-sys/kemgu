# CODEX GÖREVİ 43 — Masaüstü hedefi 6. adım: olgunlaştırma, hız ve uzun süreli dayanıklılık

Dalga 1 kuralları (`otomasyon/chatgpt/CODEX_GOREV.md` §2, §3, §5), Dalga 6 (QEMU kâhin kuralı), Dalga 18 (test altyapısı),
Dalga 40 (`belgeler/Test_Kosucu.md`). Windows/WSL2 koşucusu zamanlamaya duyarlı kapılarda aralıklı kırmızı verdiği için (C41-003) onaylayıcı tam takım YALNIZ Spark'ta: `make test_tumu_olcum`, D7c2 (D-926: yapı alanları varsayılan gizli).

**Bağlam:** KEMGU, bu makinede geliştirdiğimiz eğitim/araştırma amaçlı bir işletim sistemi ve dilidir. Hedef, seri konsollu
bir x86_64 UEFI mini PC'de günlük kullanılabilir masaüstü. Dalga 42 masaüstü ortamını getirdi (pencere yöneticisi, görev
çubuğu, menü, duvar kâğıdı, pencerede terminal/dosyalar/düzenleyici, pano, sürükle-bırak, bildirim, ölçek, ARM64 RAMFB).
Açık kalanlar: (1) **hız** — 8 pencere sürüklenirken QEMU/TCG'de kare medyanı C ile ~65 ms, öz derleyici ile ~190 ms;
(2) **uzun süreli kullanım** — 30 dakikadan uzun karışık iş yükünde bellek ve kararlılık ölçülmedi; (3) **günlük kullanım
eksikleri** — grafik ayarlar, oturumun geri yüklenmesi, çöp kutusu, birden çok çözünürlük.

**Kâhin kuralı:** Her görsel özellik QEMU QMP `screendump` ile piksel düzeyinde, beklenen görüntü Python'da aynı yazı tipi
ve düzen kurallarından ÜRETİLEREK doğrulanır (Dalga 39 `psf_kahin.py` deseni); ekran görüntüsünü kâhinin kendisinden
kopyalayıp "beklenen" yapmak YASAK. Girdi QMP `input-send-event` ile verilir. İki derleyici aynı görüntü.

**KAPSAM:** `test/ornekler/*.kem` (çekirdek ve kabuk), `runtime/*.kem`, `runtime/mimari/**`, `drivers/**`, `tests/**`,
`test/kullanici/**`, `tools/**`, `belgeler/**`, `boot/**`, `docs/**`. Kapsam DIŞI: derleyici (`src/`, `selfhost/`, `stdlib/`,
`runtime/kdl_runtime*.c` — kusuru `codex43_bulgular.md`'ye **C43-xxx**, en küçük tekrar üretimi + C/self çıktısı), derleyici
fikstürleri, `LOOP.md`, `DECISIONS_LOG.md`, `CLAUDE.md`, fiziksel makine, root/sudo, dış ağ, gerçek aygıtlar.
**`runtime/kem_heap.kem` ve `runtime/kem_tahliye.kem`'e DOKUNMA.** **Derleme belleği:** `calistir_derleme_olcum` tavanlarını
YÜKSELTME. Bir hız sorununun kökü derleyicideyse (iki derleyici arasındaki fark gibi) onu düzeltmeye çalışma: en küçük
tekrar üretimi + iki IR'ın ilgili parçası + ölçüm ile C43-xxx olarak yaz; kendi kodunda yapılabilecek iyileştirmeyi yap.

Bu koşum **insansızdır**: soru sorma, durma. Bir bölüm 60 dakikada ilerlemezse `codex43_bulgular.md`'ye kısa not yazıp geç.

## Çalışma biçimi (Dalga 31-42 ile aynı — sürdür)
- Bölümler sırayla; her bölüm: kapılar + mutasyon denetimi + ayrı commit + `docs/drivers/codex43_ilerleme.md` notu.
- **ARA TAM TAKIM — ATLANAMAZ:** 5., 10. ve 15. bölümden hemen sonra `make -k -j10 --output-sync=target test_tumu_olcum` (yalnız Spark; koşucu kullanma);
  sonuç `## Ara tam takım N`. Kırmızı düzeltilmeden ilerleme. Aynı anda birden fazla tam takım koşma.
- POZİTİF + NEGATİF şekil + mutasyon denetimi; iki derleyici aynı sonuç; aralıklı kırmızıyı tek başına 3× koş.
- Her bölümün sonunda bir örnek ekran görüntüsü `docs/drivers/dalga43_ekranlar/NN_ad.png` (belgeleme için, kâhin girdisi değil).
- Hız iddiaları ÖLÇÜMLE: önce/sonra medyan + en uzun kare, aynı makine, aynı iş yükü, en az 3 koşum; tek koşumla iddia yok.
- Yeni komut/kısayol eklediğinde kullanıcı kılavuzu ve yardım aynı commit'te güncellenir.
- En sonda draft PR: `gh pr create --draft --base main --head codex/dalga43`. Dal adını değiştirme, yeni dal açma, yeniden
  kurma (rebase) yapma. Auto-merge açma, ready yapma.

## A. Hız
1. Profil altyapısı: çekirdekte düşük maliyetli zaman damgası sayaçları (TSC / ARM sayaç) ile kare aşamalarının
   (girdi, düzen, çizim, sunum) süresi; QMP ile okunabilen bir tablo. Ölçüm kapalıyken maliyet sıfır olmalı (ölç).
2. Çizim yolu: satır kopyalarını tek döngüde 8 baytlık sözcüklerle, dolgu ve blit'i kenar kırpmasıyla; yazı tipi
   gliflerini önbellekten. Hedef: 8 pencere sürüklemede C derleyicisiyle medyan en az %40 düşüş (ölçümle).
3. Öz derleyici farkı: aynı kare iş yükünde iki derleyicinin aşama sürelerini karşılaştır; farkın ağırlıklı olduğu
   işlevleri bul. Kendi kodunla kapatılabilen kısmı kapat; kalanı C43-xxx (IR parçaları + ölçüm).

## B. Uzun süreli dayanıklılık
4. 4 saatlik karışık masaüstü iş yükü (tohumlu): terminal komutları, SSH oturumları, indirme, dosya kopyalama, düzenleyici,
   pencere aç/kapat, Alt+Tab. Her 5 dakikada canlı yığın, `kem_heap_kullanimi`, boş fiziksel çerçeve, süreç sayısı CSV'ye.
   Sızıntı eğilimi (ısınmadan sonra doğrusal artış) C43-xxx. İki derleyici.
5. Bellek baskısı: fiziksel bellek az (QEMU -m 256M) iken masaüstü açılır, tahsis başarısızlığı uygulamayı kapatır,
   çekirdek panik vermez; bildirim gösterilir.
6. Çökme ve yeniden başlatma: uygulama 100 kez çöktürülüp yeniden açılır; çerçeve ve yığın geri döner (ölç).

## C. Günlük kullanım
7. Grafik Ayarlar uygulaması: duvar kâğıdı, tema (açık/koyu/yüksek karşıtlık), yazı ölçeği, saat dilimi, klavye düzeni
   (TR-Q/US), ağ (DHCP/statik) — değişiklik `/ayarlar` dosyalarına yazılır, yeniden açılışta korunur.
8. Oturum geri yükleme: kapatırken açık pencerelerin türü, konumu, boyutu ve (terminal için) çalışma dizini kaydedilir;
   açılışta geri yüklenir; bozuk oturum dosyası güvenli varsayılana döner.
9. Çöp kutusu: dosya yöneticisinde silme `/ev/.cop` altına taşır; geri al ve boşalt; dolu disk durumunda açık hata.
10. Çözünürlük: GOP kip listesinden seçim (1024x768, 1280x800, 1920x1080); masaüstü düzeni yeni boyuta uyar; ayarda saklanır.

## D. Uygulamalar
11. Metin tarayıcı: HTTPS (Dalga 39) + HTML görüntüleyici birleşimi; adres çubuğu, bağlantı tıklama, geri/ileri, yalnız
    127.0.0.1 test sunucusuna karşı kâhin; sertifika hatası açık uyarı.
12. Resim galerisi: dizindeki PNG/JPEG küçük resimleri, ok tuşlarıyla geçiş, yakınlaştırma.
13. Görev yöneticisi: süreç sonlandırma (onaylı), CPU/bellek grafiği (son 60 sn).
14. Dosya arama: ad ve içerik araması, sonuç listesinden açma.

## E. Teslim
15. Mutasyon envanteri ve ara kayıtlar.
16. ARM64 paritesi: A ve C bölümlerindeki özelliklerin RAMFB üzerinde açılması.
17. Kullanıcı kılavuzu güncellemesi; her örnek bir kapıda.
18. İki ardışık yeşil tam takım; `codex43_ilerleme.md`, `codex43_bulgular.md`; draft PR.

## Ek havuz
1. Pencere gölgeleri ve basit animasyon (kapatılabilir; hız bütçesini aşmadan, ölçümle).
2. Klavye kısayolu düzenleyici.
3. Bildirim geçmişi paneli.
4. Masaüstü kilit ekranı (parola Dalga 41 kullanıcı ayarından; yalnız test değerleriyle).
