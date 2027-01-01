# KEMGU-OS kullanıcı ABI'si v2

x86_64'te `int 0x80` girişinde RAX çağrı numarasıdır. İlk üç argüman sırasıyla RDI, RDX ve RSI'dedir. Sonuç işaretli 64 bit olarak RAX'tadır. Diğer genel amaçlı yazmaçlar ve RFLAGS korunur. İkinci argümanın RDX'te kalması PVH ve mevcut kullanıcı koduyla uyumluluğu korur. v2 kullanıcı programları genel amaçlı yazmaçlarla derlenir. Kayan nokta ve SIMD komutları süreç kipinde #NM üretir.

ARM64 EL0, dosya ABI v2 için `svc #0` kullanır. X8 çağrı numarasını, X0/X1/X2 ilk üç argümanı taşır. İşaretli sonuç X0’dadır. Tabloda iki mimariye açık çağrılar aynı numara ve tampon düzenini kullanır. ARM'de 17 ve 18 numaraları eski minifs çağrılarıdır. Bölümlü diskte FAT32 dosyalarına erişmek için 41 ile bir fd açılır. [ARM kullanıcı sarmalayıcıları](../runtime/mimari/arm64/kem_dosya_abi.kem)

| No | Çağrı | Argüman sayısı | Argümanlar | Dönüş | Mimari |
| --- | --- | --- | --- | --- | --- |
| 5 | eski_yaz | 1 | NUL sonlu kullanıcı metni | 0 veya eski hata | x86_64, arm64 |
| 7 | eski_satir | 1 | Geri döndürülecek değer | Argüman | arm64 |
| 10 | tik | 0 | | Zamanlayıcı tik sayısı | x86_64, arm64 |
| 11 | pid | 0 | | Geçerli görev kimliği | x86_64, arm64 |
| 12 | eski_spawn | 1 | EL0 giriş adresi | Görev kimliği | arm64 |
| 13 | cik | 1 | Çıkış kodu, eski görev kipinde yok sayılır | C1 süreç kipinde dönmez | x86_64, arm64 |
| 14 | durum | 1 | Görev kimliği | 0 canlı, 1 bitmiş (çıkış kodu henüz alınmamış olsa da) veya yok | x86_64, arm64 |
| 17 | eski_dosya_yaz | 2 | NUL sonlu ad ve içerik (en çok 511 bayt) | Yazılan bayt veya eski hata. Daha uzun içerik −1 alır ve diske yazılmaz. | x86_64, arm64 |
| 18 | eski_dosya_oku | 2 | NUL sonlu ad ve 512 baytlık tampon | Okunan bayt veya eski hata. 511 bayttan uzun dosya −1 alır. | x86_64, arm64 |
| 24 | eski_ag_yolla | 2 | Ethernet çerçevesi ve bayt sayısı | Yollanan bayt veya eski hata | arm64 C |
| 25 | eski_ag_oku | 2 | Tampon, bayt kapasitesi | Alınan bayt veya eski hata | arm64 C |
| 26 | eski_satir_oku | 2 | Tampon, bayt kapasitesi | Okunan bayt veya eski hata | x86_64, arm64 |
| 27 | eski_saat | 0 | | RTC Unix saniyesi veya eski hata | arm64 C |
| 40 | abi_surumu | 0 | | 2 | x86_64, arm64 |
| 41 | ac | 2 | Yol, kip | Dosya tanımlayıcısı | x86_64, arm64 |
| 42 | kapat | 1 | fd | 0 | x86_64, arm64 |
| 43 | oku | 3 | fd, tampon, bayt kapasitesi | Okunan bayt, 0 dosya sonu | x86_64, arm64 |
| 44 | yaz | 3 | fd, tampon, bayt sayısı | Yazılan bayt. Boruya 4096 bayta kadar yazı bölünmez, yer açılana dek bekler. Okuyan kalmamışsa −32 | x86_64, arm64 |
| 45 | konumla | 3 | fd, işaretli ofset, kaynak 0 baş / 1 konum / 2 son | Yeni konum. Yazma akışında son, akışa yazılan boydur | x86_64, arm64 |
| 46 | bilgi | 2 | Yol, 32 baytlık Bilgi tamponu | 0 | x86_64, arm64 |
| 47 | dizin_oku | 3 | Dizin fd'si, tampon, bayt kapasitesi | Yazılan bayt, 0 dizin sonu | x86_64, arm64 |
| 48 | olustur_dizin | 1 | Yol | 0 | x86_64, arm64 |
| 49 | sil | 1 | Dosya yolu | 0 | x86_64, arm64 |
| 50 | sil_dizin | 1 | Boş dizin yolu | 0 | x86_64, arm64 |
| 51 | yeniden_adlandir | 2 | Eski ve yeni dosya yolu | 0 | x86_64, arm64 |
| 52 | calisma_dizini_al | 2 | Tampon, bayt kapasitesi | NUL hariç bayt sayısı | x86_64, arm64 |
| 53 | calisma_dizini_degistir | 1 | Dizin yolu | 0 | x86_64, arm64 |
| 54 | esitle | 0 | | 0 | x86_64, arm64 |
| 55 | tus_bekle | 1 | 32 baytlık TuşOlayı tamponu | 0 | x86_64 |
| 56 | saat | 1 | 48 baytlık Saat tamponu | 0 | x86_64 |
| 57 | uyu | 1 | Milisaniye (0–60.000) | 0 | x86_64 |
| 58 | baslat | 2 | Program yolu, NUL işaretçiyle biten en çok 31 ek argüman veya 0 | Çocuk PID | x86_64 |
| 59 | bekle | 2 | Çocuk PID, 16 baytlık sonuç | 0 | x86_64 |
| 60 | surec_listesi | 2 | Tampon, kayıt kapasitesi (0–8), ayrıntı için kapasiteye 256 eklenir | Kayıt sayısı | x86_64 |
| 61 | ekran_bilgi | 1 | p | 0 | x86_64 |
| 62 | ekran_yaz | 3 | sat,sut,p | 0 | x86_64 |
| 63 | ekran_temizle | 1 | renk | 0 | x86_64 |
| 64 | imlec | 3 | sat,sut,gorunur | 0 | x86_64 |
| 65 | fare_bekle | 1 | 48 baytlık fare tamponu | 0 | x86_64 |
| 66 | olay_bekle | 3 | 56 baytlık olay tamponu, maske, ms | 0 | x86_64 |
| 67 | onplan_baslat | 2 | Program yolu ve baslat ile aynı argv | Çocuk PID, -13 ön plan gerekli | x86_64 |
| 68 | piksel_satiri | 3 | Piksel y, u32 RGB dizi adresi, piksel sayısı | 0, -22 sınır, -14 adres, -13 ön plan | x86_64 |
| 69 | boru | 1 | Yazılabilir iki i64 adresi (okuma fd, yazma fd) | 0, -23 boru havuzu dolu, -24 fd yok | x86_64, arm64 |
| 70 | baslat_eslemeli | 3 | Program yolu, argv adresi, iki i64 (giriş ve çıkış boru veya soket fd, -1 varsayılan) | Çocuk PID veya negatif hata | x86_64 |
| 71 | kopyala | 2 | Kaynak ve hedef UTF-8 yol adresleri | 0 veya negatif hata | x86_64 |
| 72 | tasi | 2 | Kaynak ve hedef UTF-8 yol adresleri | Hedef yazıldıktan sonra kaynağı siler, 0 veya negatif hata | x86_64 |
| 73 | ping | 3 | IPv4 adresi, sıra, zaman aşımı (ms) | İlk ping ELF sürümünün uyumluluk çağrısı. Başarıda RTT (µs), zaman aşımında -110. | x86_64 |
| 74 | soket | 1 | tur | 1 TCP, 2 UDP, 3 ICMP. Yeni süreç fd değeri | x86_64, arm64 |
| 75 | bagla | 3 | fd, ip, port | Uzak IPv4 ve port. Portun 16. biti açıksa IPv6 TCP. Bloksuz bağlantıda -11 | x86_64 |
| 76 | baglan_dinle | 3 | fd, port, kuyruk | TCP için kuyruk 1–8, UDP için yerel porta bağlar. x86_64 TCP’de portun 16. biti yalnız 127.0.0.1 dinleyicisini seçer | x86_64, arm64 |
| 77 | kabul | 1 | fd | Kabul edilen bağlantının fd değeri | x86_64 |
| 78 | gonder | 3 | fd, adres, boy | Gönderim halkasına alınan bayt sayısı | x86_64 |
| 79 | al | 3 | fd, adres, boy | Alınan bayt veya akış sonunda sıfır | x86_64 |
| 80 | udp_gonder_hedef | 3 | fd, io, uc | io iki i64 adres ve boy, uç iki i64 IPv4 ve port | x86_64, arm64 |
| 81 | udp_al_kaynak | 3 | fd, io, uc | Bir datagram alınır, yazılabilir uca kaynak döner | x86_64, arm64 |
| 82 | dns_coz | 2 | ad, out | NUL ile biten ad, 8 baytlık IPv4 çıktısı | x86_64 |
| 83 | ag_bilgi | 2 | out, boy | 96 baytlık ağ bilgisi kaydının dolu uzunluğu | x86_64 |
| 84 | soket_secenek | 3 | fd, ad, deger | 1 bloksuz, 2 Nagle, 3 keepalive ms, 4 alım zaman aşımı ms, 5 (değer 0) bağlı TCP eşinin portunu döndürür | x86_64 |
| 85 | bekle_coklu | 3 | liste, adet, ms | En çok 16 kayıt. Her 24 baytlık kayıtta i64 fd, istek maskesi ve sonuç maskesi yer alır. 1 okuma, 2 yazma ve sonuçta 4 hata anlamına gelir. Aynı listede soket, boru ve ön plan klavyesi fd 0 beklenebilir. Hazır kayıt sayısı veya sürede sıfır döner. Geçersiz istek maskesinde −22 döner ve sonuç alanlarını korur. | x86_64, arm64 |
| 86 | icmp_yanki | 3 | fd, ip, istek | ICMP soketi. İki i64 sıra ve süre (ms). RTT mikrosaniye | x86_64 |
| 87 | yazmayi_kapat | 1 | fd | TCP yazma yarısını sonlandırır, okuma devam eder | x86_64 |
| 88 | ag_kayit | 3 | tür, indeks, 64 bayt çıktı | 1 ARP, 2 TCP/UDP (dinleyiciler dahil), 3 arayüz, 4 DHCP süreleri. Dolu 1, boş 0 | x86_64 |
| 89 | dosya_akis | 3 | fd, işlem, üst sınır | 1 dosyanın okumalık kopyasını açar. 2 yazılacak içeriği fiziksel çerçevelerde biriktirir. 3 ve sıfır sınır dosyayı yayımlar. Yayımlamadan kapatma veya süreç çıkışı birikimi bırakır. Üst sınır 64 MiB. | x86_64 |
| 90 | paket_hedef | 2 | Çıktı adresi ve tampon boyu | Yazılabilir veri bölümünü seçer, yolunu sıfır sonlandırmalı yazar. Paket işlem kilidi süreç çıkışında bırakılır. Meşgulken -16, uygun bölüm yoksa -30 döner. | x86_64 |
| 91 | islemci_sayisi | 0 | — | Çevrimiçi mantıksal işlemci sayısı. | x86_64 |
| 92 | islemci_no | 0 | — | Çağrının kullanıcı kipinden geldiği anda işlemcinin sıfır tabanlı sıra numarası. | x86_64 |
| 93 | yakinlik_ayarla | 1 | İşlemci numarası | Çağıran sürecin sonraki dilimini bu işlemciye bağlar. −1 bağı kaldırır. Başarıda 0, aralık dışı numarada −22. | x86_64 |
| 94 | islemci_kayit | 3 | İşlemci, tampon, boy | 64 bayt yazar ve 0 döner. Boy 64'ten küçükse veya işlemci geçersizse −22, aralık yazılamıyorsa −14. | x86_64 |
| 95 | kilitle | 2 | Dosya tanıtıcısı, kip | 0 bırakır, 1 paylaşımlı kilit alır, 2 özel kilit alır. Başarıda 0, başka bir süreçle çakışmada −11 döner. | x86_64, arm64 |
| 96 | sinyal_kaydet | 3 | Sinyal, işleyici, koşucu | 10 (KULLANICI1) veya 15 (SONLANDIR) için işleyici kaydeder. İki sıfır varsayılan davranışı geri yükler. | x86_64, arm64 |
| 97 | sinyal_don | 0 | — | İşleyiciden kesilen kullanıcı bağlamına döner. İşleyici dışında −22 döner. | x86_64, arm64 |
| 98 | sinyal_gonder | 2 | PID, sinyal | ARM64 işlem grubu içinde 10, 15, 18 ve 19'u destekler. x86_64 grafik sahibi 15 ile kendi kullanıcısının başka bir sürecini sonlandırabilir. Yönetici diğer kullanıcılara da erişir. Geçersiz PID −3, yetki hatası −13, kabul edilen istek 0. | x86_64, arm64 |
| 99 | masa_durum | 0 | — | Bit 0 ağ bağlantısı, bit 1 ACPI sabit güç düğmesi desteği, bit 2 bekleyen güç düğmesi olayı. Masaüstü oturumu için bit 3 kabuktan kapanış isteği. Bit 4 ABD, bit 5 Türkçe F klavye düzenidir. İkisi de sıfırken Türkçe Q etkindir. Bit 6 Caps Lock, bit 7 Num Lock durumudur. Bitler 8–23 USB olay sayacı, 24–39 güncelleme sayacı, 40 ses aygıtı, 41 WAV hata değişimi ve 42 ağ aygıtıdır. Bit 43 sabit güç düğmesiyle başlatılan sistem kapanışı, bit 44 ACPI S3 seçeneğidir. Bitler 45–52 USB ayırma sayacıdır. Bit 53 pil verisi, 54–60 yüzde, 61 şarj ve 62 kritik güç durumudur. | x86_64 |
| 100 | sistem_olcum | 2 | Tampon, boyut | 48 baytta altı 64 bit değer. Çalışma süresi ms, toplam CPU tiki, boşta tik, toplam ve serbest çerçeve, toplam ağ baytı. 80 baytlık tamponda ofset 72 açılış bayraklarını içerir. Bit 0 önceki paniği, bit 1 otomatik güvenli kipi gösterir. 96 baytlık tamponun ofset 88 alanı tamamlanan zamanlanmış yedeklerin oturum sayacıdır. 216 baytlık tamponda aynı kullanıcıya ait son betik bildiriminin sıra numarası ve UTF-8 bayt sayısı 96 ve 104'te, sıfır sonlu metni 112'de bulunur. | x86_64 |
| 101 | terminal_boyutu | 0 | — | Sütun üst 16 bit, satır alt 16 bit. Kayıt yoksa sıfır. | x86_64 |
| 102 | terminal_boyutu_bildir | 3 | Alt süreç PID, sütun, satır | 0 veya hata | x86_64 |
| 103 | piksel_dikdortgeni | 3 | Dikdörtgen tanımı, renk tamponu, piksel cinsinden satır adımı | Ön plan sürecinin GOP dikdörtgenini aktarır. Tanım sırasıyla dört 64 bit x, y, genişlik ve yükseklik alanı taşır. Renkler 32 bit RGB'dir. | x86_64 |
| 104 | piksel_satiri_oku | 3 | Satır, RGB bayt tamponu, piksel adedi | Ön plandaki grafik sahibine mevcut GOP satırını verir. Sonuç 0, sınır hatası -22, adres hatası -14, ön plan hatası -13. | x86_64 |
| 105 | masa_ayar_yaz | 3 | Kayıt türü, bayt tamponu, bayt adedi | Kurulu diskte tür 0 görünümü, tür 1 sistem ayarlarını, tür 2 grafik oturumunu, tür 3 kısayolları ve tür 4 ses ayarını saklar. Tür 4 üç bayttır (sürüm 1, düzey 0–100 ve sessiz/bildirim sesi kapalı bayrakları). Tür 3 için bir sürüm ve üç tuş/değiştirici çifti olmak üzere yedi bayt beklenir. Grafik sahibi olan yöneticiye açılır. Tür 6 ve 7, oturum sahibinin iki baytlık tema ve klavye kaydını sırasıyla yazar ve okur. Okumada kayıt yoksa 1 döner. Tür 8, en fazla 255 ASCII baytlık imzalı güncelleme adresini sıraya alır. Tür 9, güncelleme durumunu döndürür (0 boş, 1 sürüyor, 2 hazır, 3 hata). Yazma başarısı 0, hata negatif değer. | x86_64 |
| 106 | masa_gop | 1 | Kip numarası | Sıfır desteklenen kiplerin bit maskesini döndürür. 1, 2 ve 3 sırasıyla 1024×768, 1280×800 ve 1920×1080 seçer. Değişiklik hemen uygulanırsa 0, açılışa bırakılırsa 1, hata varsa negatif değer döner. | x86_64 |
| 107 | masa_kilit | 2 | Parola tamponu, bayt adedi | Grafik sahibinin kullanıcı kaydını doğrular. İki sıfır kayıt olup olmadığını sorgular. Tampon 1 ve adet 0, açılış masaüstünü beklemeye alıp yerel giriş paneline döner. Parola en çok 128 bayttır. Başarı 0, kayıtsız kullanıcı -2, erişim veya parola hatası -13, deneme beklemesi -11. | x86_64 |
| 108 | masa_ses | 3 | NUL sonlu WAV yolu veya 0, ses düzeyi, kip | Grafik sahibi kip 0 ile WAV veya bildirim tonunu kuyruğa alır. Kip 1 durumu okur, 2 izlenen WAV'ı başlatır, 3 duraklatır veya sürdürür, 4 durdurur ve 5 ses düzeyini günceller. Başarı 0, kuyruk dolu -11, erişim hatası -13, aygıt yok -19. | x86_64 |
| 109 | masa_guc | 1 | Güç eylemi | Yönetici olan grafik sahibi eylem 1 ile yeniden başlatır, eylem 2 ile ACPI S3 ister. Başarı 0, erişim hatası -13, bilinmeyen eylem -22, S3 kullanılamıyorsa -38. | x86_64 |
| 110 | masa_donanim | 2 | Yazılabilir tampon, kapasite | Grafik sahibi en çok 65536 baytlık UTF-8 donanım raporunu alır. Başarıda bayt adedi, erişim hatası -13, adres hatası -14, dar tampon -28. | x86_64 |
| 111 | usb_cikar | 1 | Bağ üzerindeki yol | Yönetici grafik oturumunun USB diskini eşitleyip ayırır. Başarı 0, etkin sistem diski -16, USB dışındaki hedef -22, aygıt veya G/Ç hatası -5. | x86_64 |
| 112 | gop_parlaklik | 1 | Yüzde | Grafik sahibi oturumun GOP çizim parlaklığını yüzde 25–100 arasında değiştirir. Başarı 0, geçersiz yüzde -22, erişim hatası -13. | x86_64 |
| 113 | dosya_kipi | 1 | NUL sonlu yol | Ext2 dosyasının dokuz okuma, yazma ve çalıştırma biti. Dosya sistemi desteklemiyorsa -95. | x86_64 |

ARM fd 0, PL011 girişine bağlıdır. ARM'da 69 numaralı çağrı süreç
içinde 4096 baytlık bir boru açar. 74 yalnız 2 numaralı UDP türünü
kabul eder. ARM UDP 127.0.0.1 ile sınırlıdır ve uç başına en çok dört
1000 baytlık datagram saklar. ARM sinyali bekleyen 85 numaralı çağrıyı
−4 ile keser. İşleyicisiz sonlandırma, süreç sonucunda 128 + sinyal
numarasını bırakır.

IPv6 TCP bağlantısı için üçüncü argüman `65536 | port` biçimindedir.
İkinci argüman, kullanıcı alanında 16 baytlık bir adresin işaretçisidir.
İlk little-endian 64 bit sözcük adresin üst yarısını, ikincisi alt yarısını
taşır. Çekirdek alanı bağlantı çağrısında okur. Mevcut IPv4 kodlaması
`fd, ip, port` olarak kalır.

40–119 v2 x86_64 çağrılarına ayrılmıştır. Bilinmeyen kullanıcı çağrıları `NOSYS` döndürür. PVH ring0 kapısı eski davranışını korur. 40–79 dışında bilinmeyen çağrının sonucu `-1` olur. Eski minifs çağrıları PVH servisidir. UEFI C1 süreçlerine minifs bağlanmadığında 17 ve 18 `NOSYS` döndürür. VFS çağrıları 41–54 FAT32 bağlamalarını kullanır.

| Değer | Ad | Anlamı |
| --- | --- | --- |
| -3 | ESRCH | Sinyalin hedef süreci bulunamadı |
| -4 | EINTR | ARM çoklu beklemesi sinyalle kesildi |
| -7 | E2BIG | Argüman sayısı veya toplam uzunluğu sınırı aştı |
| -10 | ECHILD | Beklenebilecek çocuk bulunamadı |
| -11 | EAGAIN | Süreç tablosu dolu |
| -12 | ENOMEM | Süreç için fiziksel çerçeve bulunamadı |
| -13 | EACCES | Girdi ön plana ait |
| -2 | NOENT | Yol bulunamadı |
| -5 | IO | Aygıt, FAT32 veya RTC hatası |
| -9 | BADF | Tanımlayıcı kapalı, aralık dışı veya işlem için geçersiz |
| -14 | FAULT | Tampon aralığı veya sayfa izni geçersiz |
| -17 | EXIST | Hedef dosya veya dizin var |
| -18 | XDEV | Adlandırma kaynakla aynı bağlamada olmalı |
| -20 | NOTDIR | Dizin gerekli |
| -21 | ISDIR | Dosya gerekli |
| -22 | INVAL | Kip, boyut, konum veya süre geçersiz |
| -24 | MFILE | Sürecin fd tablosu dolu |
| -27 | FBIG | Yazılacak dosya FAT32 yazıcı sınırını aşıyor |
| -28 | NOSPC | Diskte uygun küme yok |
| -30 | ROFS | ESP veya salt okunur bağlı bölüm |
| -34 | RANGE | Dizin girdisi veya çalışma dizini tampona sığmadı |
| -36 | NAMETOOLONG | Yol veya bileşen sınırı aşıldı |
| -38 | NOSYS | Çağrı numarası tanımlı değil veya eski servis bağlanmamış |
| -39 | NOTEMPTY | Dizin boş değil |

## Adres alanı ve giriş

- Yeni ET_EXEC görüntüleri `0x54200000` adresinde başlar. Kod ve veri için 4 MiB bulunur. Heap `[0x54600000, 0x54e00000)`, eşlenmemiş alan `[0x54e00000, 0x54f00000)`, yığın `[0x54f00000, 0x55000000)` aralığındadır. Yığın sonundaki sayfa argc/argv taşır. Giriş RSP değeri argc adresinin sekiz bayt altındadır.
- **Yığın koruması (1.0 H3/H5):** yığının hemen altındaki sayfa her iki x86 düzeninde de eşlenmez. Yığını aşağı aşan süreç `#PF` ile sonlandırılır (`[ad pid=N SONLANDIRILDI: #PF adr=0x54effff8 (kullanici)]`); kabuk ve diğer süreçler sürer. ARM64'te süreç yığını özel alanda (`[0x421f0000, 0x42200000)`) aşağı büyür, `0x421ef000` sayfası eşlenmez; kod en geç `0x421ef000`'da bitmelidir (`kap_yerlesim_uygun`), aşan süreç EL0 çeviri hatasıyla durur. Kapılar: `calistir_ps_qmp` (x86, QMP ile PTE=0 + davranış), `calistir_arm_yigin` (sınır, L3 girdisi, ESR/FAR); ikisi de iki derleyiciyle.
- Dalga 13 ET_EXEC dosyaları özgün 2 MiB penceresini, 0x54100000 heap başlangıcını, 0x541ef000 koruma sayfasını ve 0x541ff000 argc adresini kullanır. Segment izinleri R-X, R+NX veya RW+NX olabilir.
- Yükleyici 64 baytlık ELF başlığını ve en çok 256 girdilik program tablosunu ayrı okur. Her PT_LOAD segmenti en çok 16 KiB dosya verisi taşıyan parçalarla kendi fiziksel çerçevelerine yazılır. BSS ilk tahsiste sıfırlanır. Dosyada PT_LOAD dışında kalan içerik yüklenmez.
- Argüman sayısını argc adet u64 adres ve bir sıfır işaretçi izler. Aynı sayfanın kalanında NUL sonlu UTF-8 metinler bulunur. Argv[0] program yoludur. En çok 32 argüman desteklenir.
- İşaretçi ve uzunluk önce taşmasız pencere aralığına, ardından aralıktaki her kullanıcı sayfasına göre denetlenir. Çekirdek çıktı tamponlarında RW biti gerekir. Yol taraması en çok 4096 bayt ve bileşen başına 255 bayttır. Böylece eşlenmemiş yığın koruma sayfası da geçersiz bir çağrı tamponudur.
- Yeni düzende 3594, eski düzende 516 ardışık UEFI çerçevesi her süreç başlarken ayrılır. Çıkışta kullanıcı sayfa tabloları kaldırılır, çerçeveler aynı UEFI ayırıcısına döner. Bir sonraki süreç alanını kullanmadan önce sıfırlar.
- Arka plan stdout/stderr yazıları süreç başına tek bir 4096 baytlık satır tamponunu paylaşır. Satır sonu geldiğinde çıktı birlikte yazılır. Sınırı aşacak çağrı RANGE döndürür. Çıkışta son eksik satır da yazılır.
- Kabuk PID 0 kullanır. En çok sekiz kayıt hazır, çalışıyor, bekliyor veya çıkış sonucu bekleniyor durumunda tutulur. Her LAPIC kesmesinde kullanıcı yazmaçları saklanır. Hazır süreçler döngüsel seçilir. Süreçlerin fd tabloları ve çalışma dizinleri ayrıdır.
- `baslat` yolu argv[0] yapar. `bekle` kendi çocuğunun iki u64 alanını döndürür. Tür 0 için ikinci alan çıkış kodu, tür 1 için sonlandırma nedenidir. Ön plan süreci beklerken çocuk girdiyi devralır. Kayıt bekleme tamamlanınca yeniden kullanılabilir.
- `surec_listesi` her süreç için 96 bayt verir. İlk üç u64 alanı PID, durum ve kullanıcı kipinde tamamlanan 10 ms dilim sayısıdır. Kalan 72 baytta NUL sonlu UTF-8 program adı bulunur. Durumlar hazır (1), çalışıyor (2), bitti (3), sonlandırıldı (4), uyuyor (5), çocuk bekliyor (6), girdi bekliyor (7). Kapasite yetmezse RANGE döner. Ayrıntılı kip 112 baytlık kayıt döndürür. Ofset 96 ve 104’te sırasıyla fiziksel 4 KiB çerçeve sayısı ve kullanıcı kipi CPU süresi (mikrosaniye), u64 olarak bulunur.


## Dosya ve girdi biçimleri

- `ac` kipinde 0 salt okuma, bit 0 okuma/yazma, bit 1 oluşturma, bit 2 her yazıyı sona ekleme, bit 3 açarken kesme, bit 4 dizin açmadır. Oluşturma, sona ekleme ve kesme yazma kipini gerektirir. Dizin kipi tek başına kullanılır.
- 0/1/2 konsola ayrılmıştır. 1/2 ile `yaz` seri ve ekran akışına gider. Klavye olayları `tus_bekle` ile alınır. 3–15 süreç fd'leridir. Bir çağrıda en çok 16 KiB okunur, 4 KiB yazılır. FAT32 değiştirme planı dosya başına 64 KiB ile sınırlıdır. Daha büyük dosyalar okunabilir.
- Bilgi yapısı dört little-endian u64 alandır: bayt boyutu, dizin bayrağı (0/1), FAT değiştirme tarihi, FAT değiştirme saati. Dizin okuma, UTF-8 ad ve satır sonundan oluşan bütün girdiler döndürür. Dizinin adını `/` izler. Bir girdi sığmazsa bölünmez. Yol tabanlı yeniden adlandırma aynı bağlamada dosyayı kopyalayıp kaynağı kaldırır. Kaldırma başarısızlığında iki dosya korunabilir.
- Çalışma dizini tamponu NUL sonlandırılır. Süreç kabuğun çalışma dizinini devralır ve sonraki değişiklikler süreçte kalır. Yazılabilirlik ve ESP denetimi kabukla ortaktır.
- TuşOlayı dört little-endian u64 alandır: set 1 tuş kodu (E0 için bit 8), Unicode kod noktası (yoksa 0), basma (1) veya bırakma (0), değiştiriciler. Değiştiriciler shift=1, ctrl=2, alt=4, altgr=8, caps=16. Ön plandaki süreç PS/2 IRQ halkasından veya USB HID'den giriş alır. Onu başlatan Enter tuşunun bırakması sürece iletilmez. Çıkıştan sonra giriş yeniden kabuğa gider.
- Saat altı little-endian u64 alandır: yıl, ay, gün, saat, dakika, saniye. `uyu` çağrısı UEFI LAPIC tiklerine göre 10 ms'ye yukarı yuvarlanır. `tik` sistem açılışından beri tik sayısını verir.

Ön plan ekranı sol üst hücreden (0,0) numaralandırılır. Bilgi dört u64 döndürür (sütun, satır, piksel genişliği, piksel yüksekliği). Ekran yazısının üçüncü argümanı NUL sonlu UTF-8 adresi, ön renk ve arka renkten oluşan üç u64 alanlı yapıdır. Renkler 0xRRGGBB biçimindedir. Bir satıra sığmayan metin RANGE, ekranı olmayan bir sistem ENODEV (-19) döndürür.

Fare kaydında altı u64 bulunur (işaretli dx, işaretli dy, x, y, düğmeler, işaretli tekerlek). Ekranda sağa ve aşağı doğru artış pozitiftir. Tekerlek aşağı çevrilince +1, yukarı çevrilince −1 gelir. PS/2 kimlik 3 dört bayt, kimlik 0 üç bayt gönderir. HID raporunun işareti aynı yöne çevrilir. Kabukta `hassasiyet 1..4` hareketi ölçekler. Varsayılan 1 doğrusal, 2–4 düzeylerinde mutlak değeri 8 pikselden büyük eksen bir ek katsayı alır. Basılı yazı ve gezinme tuşları 500 ms sonra 50 ms arayla yinelenir. Sol/sağ/orta düğmeler bit 0/1/2 kullanır. Birleşik olayda ilk u64 türdür (0 zaman aşımı, 1 tuş, 2 fare). Kalan 48 baytta ilgili olay yer alır. Maske 1 tuş, 2 fare, 3 ikisi. Süre -1 sınırsız, 0 hazır olayı sorgular, 1–60.000 ms LAPIC saatine yukarı yuvarlanır.

Ön plan süreci bir etkileşimli çocuk açarken 67 ile ekran ve girdi sahipliğini çocuk çalışmaya hazır olmadan devreder. 59 ile çocuğu topladığında sahipliği geri alır.

### Kabuktan program bulma

Bir yol ayıracı içeren ad çalışma dizinine göre çözülür. Yalın adlar için kabuk gerekirse `.elf` uzantısını ekler. Önce `/bin` içinde, ardından açılış bölümüyle aynı fiziksel aygıtın diğer bağlı bölümlerindeki `/bin` dizinlerinde arar. İlk eşleşme çalışır. `sonuc` en son toplanmış sürecin çıkış kodunu verir. Komut geçmişi 32 satırdır. Tab, imlece kadar yazılan yolun ortak önekini tamamlar ve birden çok eşleşme varsa adayları listeler.

QEMU xHCI üzerinde USB HID tamamlamaları MSI-X vektör 65'i kullanır. ISR cihazın kesmesini ve LAPIC EOI'yi onaylar. Bekleyen klavye ve fare aktarımları TRB adresi, yuva ve uç ile eşlenir. Bekleyen kullanıcı süreci fiziksel CPU'yu bırakır. PS/2 için IRQ1 ve IRQ12 halkaları aynı olay biçimini besler.

Boru havuzu sekiz adet 4096 baytlık halka içerir. Yazma en fazla 4096 baytlık çağrıyı bütünüyle kabul eder veya yer açılana kadar süreci uyutur. Eksik okuma geçerlidir. Son yazar kapandığında kalan baytlar okunur ve ardından EOF gelir. Okur kalmadığında yazma -32 döner. Eşlemeli başlatma uçlara çocuğun ayrı referanslarını ekler. Ebeveyn kendi uçlarını kapatır.

71 ve 72 numaralı çağrılar dosya aktarımı için kabukla aynı VFS yolunu kullanır. Her yol NUL sonlandırmalı UTF-8'dir. Kaynak belleği okunabilir olmalıdır. Hedef salt okunursa EROFS, yazma sınırı aşılırsa EFBIG veya ENOSPC döner. 51 numaralı yeniden_adlandir farklı bağlama noktaları arasında EXDEV döndürür. 72 numaralı tasi hedefi yazdıktan sonra kaynağı kaldırır. Hedef yazılmışken kaynağın silinmesi başarısız olursa hata döner ve iki kopya da kalabilir.

## Soketlerin bellek düzeni ve bekleme

Bir süreçte fd 0–15 aralığındadır. Yeni soket en küçük boş fd’yi 3’ten başlayarak kullanır. 74 numaralı çağrı TCP, UDP veya ICMP uç noktası açar. 42 numaralı kapatma çağrısı bütün fd türlerinde ortaktır. Bir soket 70 ile çocuğun standart girdisine, çıktısına veya ikisine birden eşlenebilir. Son sahip kapattığında ya da süreç sonlandığında bağlı TCP akışı FIN gönderir. 87 ile yalnızca yazma yönü kapatılabilir.

IPv4 adresi ağdaki dört sekizlinin sayısal değeridir (örneğin 192.0.2.1 için 3221225985). Adres, port, işaretçi, uzunluk ve süre alanları kullanıcı belleğinde x86_64 yerel düzeninde sekizer bayttır.

| Çağrı | Tampon |
|---|---|
| 80, 81 | `io` iki alandır (bayt tamponu adresi, tampon boyu). `uc` iki alandır (IPv4, port). 81 kaynak adresini ve portunu yazar. Bir okumada bir datagram tüketilir. |
| 83 | Sırasıyla MAC, IPv4, önek, geçit, DNS, NTP, DHCP bitiş anı (monoton ms), RX çerçeve, TX çerçeve, RX bayt, TX bayt, TCP yeniden iletim. Tampon 96 bayttır. |
| 85 | Her kayıt fd, istenen bitler, dönen bitler alanlarından oluşur. Okuma 1, yazma 2, hata 4. Her çağrıda dönen alan yeniden yazılır. Sonuç hazır kayıt sayısıdır. Süre sıfırsa hemen döner. |
| 86 | İstek tamponu iki alandır (ICMP sıra numarası, zaman aşımı ms). Sonuç RTT mikrosaniye veya negatif hatadır. |

Bloksuz okumada veri yoksa `-11`, dolu fd tablosunda `-24`, sınırlı soket veya TCP havuzu doluysa `-105`, kullanımda olan dinleme portunda `-98`, zaman aşımında `-110` döner. TCP’de okumanın sıfır dönmesi veri sonudur. Dinleme kuyruğu 1–8 aralığında seçilir. UDP’de her sokette dört datagramlık kuyruk vardır. Alım süresi ve keepalive milisaniye cinsindendir.


### İşlemci kaydı

64 baytlık kayıtta sekiz küçük uçlu 64 bit alan bulunur. Sırasıyla işlemci numarası,
APIC kimliği, LAPIC tıkı, bu işlemcide çalıştırılan farklı PID sayısı, açılıştan beri boşta
tık yüzdesi, başka kuyruktan çalınan dilim sayısı, çalışan PID ve hazır süreç
sayısıdır. PID sıfırsa o anda kullanıcı süreci yoktur. Bir süreç başka bir işlemcide
devam edebileceğinden iki bağımsız çağrı arasındaki işlemci numarası değişebilir.
98–99 sonraki genişletmelere ayrılmıştır.

`sinyal_kaydol` adlandırılmış bir KEMGU işlevini işleyici
olarak alır. İşleyici ve koşucu yürütülebilir kullanıcı
sayfalarında olmalıdır. Geçersiz sinyal −22, geçersiz
adres −14 döndürür. Aynı türün bekleyen sinyalleri
birleşir ve işleyici çalışırken yeni çağrı ertelenir.
İşleyici eşzamansız çalıştığı için kesilen kodla paylaşılan
ayırıcı ve diğer yeniden girilemeyen kitaplık yordamlarını
kullanmayın.

Dosya kilitleri danışmalıdır. Süreçler çakışmayı `kilitle` çağrısıyla
denetler. FAT32 dizin kaydı ve ext inode numarası, aynı dosyanın farklı
adlarını ortak anahtara çözer. RAM dosyalarında bağlama içindeki yol
kullanılır. Tanıtıcı kapanınca kendi kilidi, süreç çıkınca o sürecin
bütün kilitleri bırakılır. Geçersiz tanıtıcı −9, geçersiz kip ya da
dosya olmayan uç −22, dolu kilit tablosu −37, desteklenmeyen dosya
sistemi −95 döndürür. Başarısız yükseltme mevcut kilidi korur.

`sis_yakinlik_ayarla(sis_islemci_sayisi()-1)` son çevrimiçi işlemciyi seçer. Başarıdan sonra `sis_islemci_no()` ile seçimi okuyun. `sis_yakinlik_ayarla(-1)` süreç için iş çalmaya yeniden izin verir. `calistir_bm_x86_belge15` örneğin çıktısını QMP'deki işlemci sayısıyla karşılaştırır. [Çalışan kullanıcı programı](KEMGU_OS_Program_Yazma.md#süreci-bir-işlemciye-bağlama)
