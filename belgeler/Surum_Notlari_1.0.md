# KEMGU 1.0 sürüm notları · Taslak

[Yayın kararı](KEMGU_1.0_Hedefi.md) henüz verilmedi. [Uyumluluk
kapsamı](surum/1.0.md) ve aşağıdaki deneyler taslağın durumunu gösterir.
Yerel kurulum provasının adı `1.0.0-aday1`. Yayın numarası henüz kesinleşmedi.

**1.0 kapsamı.** Dil, kendi kaynağını derleyen KEMGU derleyicisi, standart
kütüphane ve KEMGU-OS aynı projede geliştirilir. Kaynak uyumluluğu sözü
taslaktır. [Hedef tablosunda](KEMGU_1.0_Hedefi.md#durum-tablosu) H2 için
anahtar sözcük sayımı, H3 için bir açık garanti örneği (G109) var.
H4–H6 için fiziksel x86_64 bilgisayarda 24 saatlik hizmet, günlük kullanım
ve sekiz saatlik masaüstü kabulü bekleniyor. H7 için fiziksel ARM64 kart
deneyi açık. H8 kurulum ve belge doğrulamasını kapsıyor.

[Linux aday paketinde](Kurulum_Paket.md) dil araçları konak mimarisine
özgüdür. Sistem arşivi x86_64 UEFI ve ARM64 virt seri kabuklarını içerir.
QEMU ağ kartı kapalıdır. Sanal diskteki değişiklikler kapanışta kaybolur.
Paketin kurulumu ve iki açılış için depoda
`make -f tests/drivers/Makefile.drivers calistir_surum143` çalıştırılır.
Aşağıdaki masaüstü, USB ve ağ deneyleri depodan ayrıca hazırlanan
imajları kullanır. Altı uygulama H6'nın önerilen listesidir.
Android, dinamik çağrı ve yeni kripto ilkelleri 1.0 kapsamının dışında.
Ses ve Lean DRF V2 için sahibinin kararı bekleniyor.

## Denenebilen özellikler

- Tek baytlı metin aramaları, JSON kaçışı ve ikili yazma hızlandı. `make calistir_stdlib_check` davranışı sınar. [Ölçümler](../docs/drivers/codex113_bulgular.md) CPU süresini ve bellek maliyetini karşılaştırır.
- [Derleyiciyi kur](kurulum/README.md) ve [ilk programı](../README.md#ilk-program) çalıştır. Temiz kopyada tohumdan derleme, 42 ve 21 çıktıları ile dil sunucusu bağlantısı `make calistir_kurulum` ile sınanır.
- [Dil kitabında](kitap/01-baslangic.md) çalışan örnekler ve reddedilen programlar var. Çıktı ve tanı kodlarını `make calistir_kitap` denetler.
- [Sanal makinede](KEMGU_Kurulum.md) ARM64 seri kabuğunu, x86_64 USB açılışını ve imzalı PXE ile masaüstünü `make calistir_kurulum_qemu` ile dene.
- [Kılavuzdaki](KEMGU_OS_Kullanici_Kilavuzu.md) komutları ve Dosyalar üzerinden yardım metnini açmayı `make calistir_kilavuz` sınar.
- [Kullanıcı programlarını](KEMGU_OS_Program_Yazma.md) derleyip x86_64 konuğunda çalıştırmak için `make calistir_bm_x86_belge15` kullan.
- Deney betikleri yüklüyse terminalde `calistir /ev/bin/a.ks` betiğin çıktısını ve çıkış kodunu gösterir. Görev yöneticisinde bir işi seçip Delete ile durdur. `make calistir_betik105` iki mimaride sınar.
- Terminal, Dosyalar, düzenleyici, görüntüleyici, ayarlar ve görev yöneticisi ARM64 RAMFB ve x86_64 GOP üzerinde aynı masaüstü oturumunda çalışır. `make calistir_masa_eslik117` her pencereyi klavye ve fareyle ayrı açıp kapatır, Türkçe metnin ve tema ayarının yeniden açılışta korunduğunu sınar.
- KEMGU-OS kullanıcı programları iki mimaride de `dosya_parca_oku` ve `dosya_parca_yaz` kullanabilir. `make calistir_dosya_parca117` FAT ile `/ram` üzerinde yazma ve okumayı, ext4 üzerinde okumayı ve yazmanın reddedildiğini sınar. [Dosya ve bellek ölçümleri](../docs/drivers/codex117_bulgular.md) deneyin sınırlarını açıklar.
- x86_64 PXE hizmet imajı programları salt okunur RAM diskinden açar. HTTP sunucusu geçici dosyaları sunar. QEMU denemesinde iç diske ve USB belleğe yazılmaz. `make calistir_pxe107` bunu sınar.
- x86_64 masaüstünde fare hareketi menünün yalnız örtülen satırlarını yeniler. `make calistir_gecikme107` çizim sayılarını ve ekran görüntüsünü denetler.
- ARM64'te dört sanal işlemci sekiz ELF işini paylaşır. `make calistir_arm_smp105` 200 süreç kapandıktan sonra açık veri dosyası kalmadığını sayar.
- Seri kabukta Ctrl+C, yazdığın satırı veya `bekle` komutunu iptal eder. `sonuc` komutu 130 gösterir. Arka plan işi sürer. İki mimaride bu davranışı ve HTTP bağlantılarının kapanışını `make calistir_kapanis111` sınar.
- `make calistir_bellek111_uzun` iki mimaride tuş, terminal çizimi, sayfa açma ve kabuk komutları için ısınma sonrasındaki 1.000 işi ölçer.
- [Hızlı program yazmak](kitap/17-hizli-program.md) bölümünde döngü ve sayı okuma örnekleri var. `make calistir_olcum112` on bir işin çıktısını ve işlem sayılarını karşılaştırır.

## Kaynağını güncelle

- Kilit, semafor, bariyer, soket ve dosya tutamaçları artık `metin` değil, kendi tipleridir. Ham yerleşiği `değişken k: metin = kilit_olustur();` diye bağlayan kod tipi yazmamalı ya da yeni adı (`KilitTutamacı`, `SemaforTutamacı`, `BariyerTutamacı`, `SoketTutamacı`, `DosyaTutamacı`) yazmalı. `dosya_oku`, `dosya_dizin_listele` ve `soket_al` sonucunu `metin_gecerli` ile sına. Kapatılmış tutamacı kullanmak ya da ikinci kez kapatmak panik verir. [Kural](dil/KEMGU_Dil_Tanimi_1.0.md#dt-yer-003). `make calistir_tutamac` sınar.

## Bilinen sınırlar

- Masaüstü kabul imajında klavye ve fare olaylarını çekirdek kuyruğuna betik ekler. `make calistir_masa_kabul120` QEMU'da pencere sırasını ve altı uygulamanın çizimini sınar. [Bu prova](../docs/drivers/codex120_bulgular.md) fiziksel ekranı veya USB girişini doğrulamaz.
- Kaynak kurulumunun küçük x86_64 USB imajında `wc` yok. [ARM64 seri kabuğunda](kullanici/arm.md) sözcük sayma örneği çalışır. Önce `yardim` ile o imajın komutlarına bak. [C92-001](../docs/drivers/codex92_bulgular.md) bu farkı gösterir. `make calistir_kurulum_qemu` hem listeyi hem eksik komutun yanıtını sınar.
- Çok baytlı karakter sabitlerinin değerine dayanarak taşınabilir kod yazma. [C81-003](../docs/drivers/codex81_bulgular.md) ve [açık dil kararları](dil/KEMGU_Dil_Tanimi_1.0.md#kararlar) bu davranışı uyumluluk kapsamı dışında tutuyor. `make calistir_dil_tanimi` örnekleri denetler.
- Tanı ve panik iletilerinin birebir metni değişebilir. Otomasyonda tanı kodunu ve hata sınıfını kullan. [C81-005 ve C81-006](../docs/drivers/codex81_bulgular.md) bu ayrımı açıklar. `make calistir_kitap` ret ve panik örneklerini çalıştırır.
- İki mimarideki QEMU ağ deneyi dört dinleyici, 16 etkin TCP akışı ve bir dinleyicide dört bekleyen bağlantıyı kapsar. ARM64 konuğunda yerel SSH sunucusu yok. [Dalga 105](../docs/drivers/codex105_bulgular.md) sınırları açıklar. `make calistir_ag105` ölçer.
- Önceki masaüstü oturumu iki mimaride QEMU'da sekiz saat ölçüldü. [Dalga 107](../docs/drivers/codex107_bulgular.md) tabloyu verir. Yeni altı uygulamalı kabul imajının fiziksel makinede sekiz saatlik sonucu yok. `make calistir_omur105_8s` koşuyu yineler.
- Kaynak kurulumunun QEMU kapısında ARM64 kabuğu, x86_64 USB ve PXE açılışları sanal makinede denenir. Fiziksel ARM64 kartı için kurulum sonucu yok. `make calistir_pi_kuyruk` deneyinde bariyerler kaldırıldığında QEMU’da da kayıp görülmedi. [Dalga 105](../docs/drivers/codex105_bulgular.md) bu sınırı kaydeder. `make calistir_kurulum_qemu` sanal açılışları sınar.
