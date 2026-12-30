# Masaüstü ayarlarının kaydı

Açılışta `masa_erisim_oku` ortak değerleri okur. Ardından
`masa_kisisel_oku` hesap tercihlerini, `masa_boyut_degistir` ölçeği,
`masa_erisim_uygula` renkleri ve yazı boyunu uygular. Kurulu veri
bölümü yoksa görünüm değişiklikleri oturumla sınırlıdır.

| Alan | Kayıt ve yazma anı | Açılışta okuyan |
|---|---|---|
| Klavye (TR-Q, US, TR-F), tema (normal, karşıt, koyu, açık) | Hesap varsa seçim anında /sistem/masa-UID, iki bayt. Yoksa ortak klavye ve görünüm | masa_kisisel_oku, 105/7 klavyeyi de kurar |
| Yazı boyu, yumuşatma, efektler, ortak tema ve duvar yolu | /ayarlar/erisim, F2/F3/F4/F9 ya da seçim ve yol onayı | masa_erisim_oku ve masa_duvar_yukle, boş yolda /ayarlar/duvar |
| Parlaklık, boşta kapanma | /ayarlar/ekran, F5/F6 ile yüzde ve beş saniye birimleri | masa_erisim_oku ve sis_gop_parlaklik |
| Düzey, sessiz, bildirim sesi | /ayarlar/ses, görev çubuğunda fare ile, sürüm 1 | masa_erisim_oku, ses_ayar_coz |
| Üç uygulama kısayolu | /ayarlar/kisayol, tuşu atarken veya silerken, sürüm 1 | masa_kisayol_oku |
| UTC farkı, klavye, tekrar gecikmesi ve hızı, otomatik tema, güç düğmesi | /ayarlar/sistem.cfg, Enter veya F7/F8/F11 ile masa_ayar_sistem | ayar_coz ve platformun sistem ayarları, hesap tercihi öncelikli |
| Arayüz | Aynı dosya, F10. Dalga 270'te %125 oturumluk, %100 varsayılan olduğundan yazılmıyor | masa_erisim_oku, açık seçim yoksa 1920×1080 ve üzerinde %200 |
| Ekran kipi | sistem.cfg içinde ekran, GOP önizlemesinde ikinci Enter ile | Açılış yazılımı ve masa_erisim_oku, gerçek boyut sis_ekran_bilgi ile |
| DHCP veya sabit IPv4, adres ve önek, geçit, DNS, DNS2 | sistem.cfg içinde Genel sekmesinden onayla, Ağ sekmesinde ESP AYAR.TXT içinde ag_ipv4 | ayar_coz ardından ayar_esp_ag, ESP öncelikli |
| Oturum aç/kapat, pencere ve dizinler | sistem.cfg içinde oturum, çıkışta /ayarlar/masa.dat, kabukta oturum.dat | masa_oturum_oku, masa_oturum_kur ve kabuk |
| Açılış seçenekleri (NTP, günlük, sürücü seçimi) | ESP AYAR.TXT, F12 ile yönetici onayında | Önyükleyici ve masa_efi_oku |
| Simgeler ve menü | /ev/.masa_simgeleri bırakmada, /ayarlar/menu dışarıdan hazırlanır | masa_simgeler ve menü yükleyicisi |
| Elle tarih ve saat | Yönetici onayında bellekte saat_farki | Her oturumda RTC'den başlar |

Saat dilimi ile elle kurulan saati, içerik yazısı ile masaüstü
ölçeğini ayrı değerlendir. Uygulama belgeleri, tarayıcı geçmişi,
kilit parolası ve yedekleme hizmeti masaüstü tercihleri dışındadır.
