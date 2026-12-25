# Dalga 103 bulguları

H7 için 74 kullanıcı programı ARM64 ve x86_64 ELF'i olarak derlendi ve FAT üzerinden başlatıldı. 64 programda standart çıktı ve çıkış kodu aynıydı. Buna hatalı girdiyle iki tarafta da aynı tanıyı veren programlar dahil. H6 için ARM64'te EL0 masaüstü çalıştı. Kurulum ve kalıcı ayar eşliği açık kaldı.

## A — Adres uzayı ve süreç ömrü

- Ortak ELF denetimi gerçek PT_LOAD boyunu, izinleri ve giriş adresini denetliyor. Sanal aralık 0x54200000–0x55000000. Yığının son 1 MiB'ı yazılabilir ve çalıştırılamaz. Altında eşlenmeyen bir sayfa var. Heap ilk veri erişiminde 4 KiB büyüyor.
- ARM64'te DTB ile denetlenen 0x45200000–0x46000000 aralığında 3.584 çerçeve var. QMP ile iki canlı işin TTBR, ASID, alt tablolar ve yapraklarını okuduk. ASID 32 ve 33 için 272'şer fiziksel çerçeve ayrık çıktı. Yazılabilir ve çalıştırılabilir ortak sayfa yoktu. Yığın sınırında çalışan program döndü, sınırı geçen 139 ile sonlandı. Yüz turda her çıkışta iş ve sahip tabloları boştu.
- İki mimari çerçeve ayırıcısını, ELF denetimini, argv/env yerleşimini, PID ve boş yuva seçimini, uyku sonu hesabını ve yakalanabilir sinyallerin önceliğini paylaşıyor. x86 ardışık alan, ARM ayrı sayfalar alıyor. ARM sahip tablosu, iş kayıtları, zamanlayıcı ve sinyal çerçevesi mimariye özgü kaldı. ARM ELF işleri açılış işlemcisinde kesmeli dilimler kullanıyor. AP'lere dağıtım yok. 93 yalnız geçerli işlemciyi veya serbest seçimi kabul ediyor.
- İki işin v0, v31, FPCR ve FPSR değerleri zamanlayıcı kesmeleriyle sınandı. Gömülü 64 KiB tanık programları eski ABI yolunda kalıyor. Dosyadan gelen ELF'ler ayrı adres uzayını kullanıyor.

## B — Kullanıcı ABI'si

`test/ornekler/kem_os_vfs_ortak.kem` iki mimarinin çağrı numaralarını ve dağıtımını içeriyor. Hizmetlerin içinde hâlâ ayrı çekirdek yolları var. 102 tablosundaki eksiklerin durumu aşağıda.

| Numaralar | ARM64 dosya ELF'i |
| --- | --- |
| 55–60 | Tuş, saat, uyku, başlatma, çocuk bekleme ve süreç listesi |
| 61–68 | RAMFB bilgisi, metin, temizleme, imleç, girdi, olay, ön plan ve piksel satırı |
| 69–72 | Boru, uç eşlemeli çocuk, kopyalama ve taşıma |
| 73, 75, 77–79, 82–84, 86–88 | ELF ağ vekili eksik, -95. Var olan UDP ve çoklu bekleme yolu ayrı |
| 89–90 | Dosya akışı ve paket hedefi. ARM akış tamponu en çok 1 MiB |
| 91–94 | İşlemci sayısı, numara, sınırlı yakınlık ve kısmi sayaçlar |
| 96–98 | Sinyal kaydı, kesilen bağlama dönüş, sinyal gönderme |
| 99–104 | Klavye durum bitleri, kısmi sistem ölçümü, terminal boyutu, dikdörtgen yazma ve satır okuma |
| 105–112 | -95. RAMFB'de GOP ve x86 güç/aygıt hizmetleri yok. Ayar ve kilit vekillerinin eksikliği yazılımsal |
| 113 | Dosya kipi |

`abi103.kem` bozuk adres, üst sınırı kesen tampon, sonlandırılmamış yol, büyük uzunluk ve iki geçerli sayfaya yayılan ölçüm kaydı deniyor. Akışa üç bayt yazıp yeniden açarak okuyor. Bütün çağrıların her argümanı için üçlü olumsuz matris tamamlanmadı. Desteksiz hizmetlerde -95, donanım eşliğinin kanıtı sayılmadı.

Ortak kullanıcı dizininde 14 dosya ve 2.485 satır var. 2.477 satır önceki x86 dosyalarından değişmeden taşındı. Her dosya için `git show 1814b00b:runtime/kullanici/x86_64/<ad>` ve ortak sürümün `splitlines()` sonuçlarının Python Counter kesişimi toplandı. Eski 13 yolu sembolik bağlar koruyor. Bağları metin olarak açan dosya sistemleri sınanmadı. Kapı, başlangıç, rastgelelik ve programa özel assembly parçaları mimari dizinlerinde. ARM'de bulunmayan rastgelelik kaynağı hata veriyor.

## C — Program karşılaştırması

`tests/qemu/program103.py` iki konukta aynı komutu çalıştırıyor. x86'nın kabuk sonekini yalnız program adı, PID yapısı ve gerçek çıkış kodu uyuyorsa çıkarıyor. Kalan baytlar ve çıkış kodu birlikte karşılaştırılıyor. Süre aşımı iki tarafta da görülse bile eşit sayılmıyor. Yeni bir fark kapıyı düşürüyor. Altı örneğin ayrıca sabit çıktı ve sıfır çıkış koşulu var. Dosya girdisi `bir iki uc\n`, aritmetik girdisi `4+3`, derleyici girdisi küçük bir ana işlev. Özel girdi verilmeyen programlar `--yardim` alıyor. Bu koşum etkileşimli uygulamaların bütün işlevlerini kapsamıyor.

| Program | ARM64 | x86_64 | Açık fark |
| --- | --- | --- | --- |
| cozumle | DNS -95, çıkış 1 | DNS -2, çıkış 1 | ARM DNS vekili yok |
| dosyalar | 2 | Dizin açılamadı -2, çıkış 3 | Grafik ve dizin başlangıç koşulları farklı |
| duzenle | 3 | süre aşıldı | Grafik girdisi yok |
| ekranden | 1 | süre aşıldı | Ekran etkileşimi gerekiyor |
| isden | IS HAZIR, çıkış 3 | 2 | Ağsız konuklarda soket yolları farklı |
| kaynakden | 2 | süre aşıldı | Etkileşimsiz oturumda tamamlanmadı |
| merhaba | merhaba.elf, çıkış 2 | /diskler/usb0p2/bin/merhaba.elf, çıkış 2 | argv[0] yol öneki |
| saat | 2 | süre aşıldı | Grafik oturumu gerekiyor |
| sinyal | süre aşıldı | süre aşıldı | Dışarıdan sinyal bekliyor. Ayrı ARM deneyinde SONLANDIR işleyicisinden döndü |
| tus | SAAT OK, TUS_HAZIR, çıkış 6 | süre aşıldı | Tuş girdisi yok |

### EL0 masaüstü ve kabuk

`masa103.py` seri kabuktan `baslat masaustu oturum` çalıştırıyor. SVC 66'da bekleyen kaydın dönüş adresini ve çıkışta iş tablosunu kontrol ediyor. Gerçek virtio girişleri, PSF hücreleri ve konuk kapandıktan sonra FAT içeriği denetleniyor. Altı uygulama, kopyala/taşı/sil, UTF-8 düzenleme, PNG, JPEG, bozuk resimden dönüş ve görev yöneticisinden çocuk sonlandırma geçti. On pencere ve on ısınma turundan sonraki yüz aç-kapatta boş çerçeve sayısı 2.656'da kaldı. Oturum bitince 3.584'e döndü.

En küçük kalıcılık engeli, geçerli üç baytlık `20\n` tamponuyla `sis_masa_ayar_yaz(0, p, 3)` çağrısının -95 dönmesi. Kurulu sistem ayar bölümü ve yeniden açılış doğrulanamadı. Dalga 102'nin tüm senaryoları EL0'da kanıtlanmadığı için eski RAMFB uygulama işleyicilerinden silinen satır sayısı **0**. ELF kurulu olmayan örneklerde eski masaüstü yolu duruyor.

Ortak kabuk oturumu gerçek hesap işini durdurup sürdürür, sonlandırır ve ön plana alır. ARM'de boru ve yönlendirme gerçek echo ve wc ELF'leriyle sınandı. Kabuk boru aşamaları en çok 64 KiB ara veri taşıyor. Çocuk dosya tanıtıcılarının ortak boru uçları ayrı sınanıyor. Betikler için `calistir` kullanılabilir.

## C103 kayıtları

Derleyici veya ayırıcı kusuruna indirgenmiş yeni bir örnek bulunmadı. Açık maddeler süreç yönetimi, hizmet kapsamı ve doğrulama eksikleri.

## 1.0 sonrası

Bu dalgada H6 ve H7 dışına çıkan bir özellik eklenmedi. 1–9'daki açık maddeler nedeniyle ek havuz başlatılmadı.
