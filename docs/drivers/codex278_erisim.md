# Klavye ile erişim envanteri

Taban 9f1d15994. Kapsam, masaüstü menü türleri ve masaustu.kem içindeki
olay dağıtımı. Harici terminal programlarının kendi tuşları kapsam dışı.
Satırlar kaynak incelemesi sonucudur. Koşulan örnekler bulgu kaydında.

| Uygulama veya katman | Mevcut klavye yolu | Tabanda eksik ya da sorunlu |
|---|---|---|
| Terminal | Satır, seçim, geçmiş, pano ve iş denetimi | Çıktıda serbest seçim, orta tuş, çocuk programa işaretçi iletimi |
| Hesap makinesi | İfade, geçmiş, F2 ve sayfalama | Çıktı seçimi ve başlık döngüsü |
| Dosyalar | Liste, üst dizin, görünüm, işlemler, çöp, F1, arama | Sürükleyerek bırakma, disk sütununa doğrudan tıklama, geri sekme |
| Düzenle | İmleç, seçim, arama, derleme, kaydetme ve klasör seçme | Tanı satırına tıklama, sürüklenen dosyayı alma |
| Görüntüleyici | Gezinme, büyütme, sığdırma, metin araması | Başlıkta geri sekme |
| Resim galerisi | Dizin, küçük resimler ve oklar | Başlık döngüsü |
| Dosya arama ve genel arama | Alan, tür, sonuç ve Enter | Başlık döngüsü |
| Ayarlar | Genel, ağ, açılış, ekran, saat ve metin istemleri | Ağ ve metin girişinde başlık döngüsü yok |
| Görev yöneticisi | PID seçimi, süre, çekirdek, kopya ve sonlandırma | Başlıkta geri sekme |
| Okuyucu ve Metin tarayıcı | Adres, yer imleri, geçmiş, bağlantı, form ve sekme | Alt+Sol/Sağ geçmişte kullanılıyor. Yatay taşıma ve başlık döngüsü yok |
| Takvim | Tarih seçimi ve not girişi | Varsayılan menüde saat alanının sol tık karşılığı yok |
| Saat | Kronometre, zamanlayıcı ve alarm | Saat alanının sağ tık karşılığı yok |
| Müzik | Ctrl+Alt+M, parça, dizin, çalma ve ses | Görev çubuğu sessiz ve çıkış düğmeleri ayrı. Başlık döngüsü yok |
| Arşiv yöneticisi | Dosyayı açma, üye seçme ve çıkarma | Başlık döngüsü |
| Sistem Bilgisi, Günlükler, Güncelleme geçmişi, LLVM IR, Masaüstü Yardım | Belgeyi açma ve kaydırma | Başlık döngüsü |
| Uygulama ve güç menüleri | Alt+F1 ve Alt+Shift+F1, oklar, Enter, Esc | Shift+Tab ileri gidiyor |
| Son dosyalar, pano, bildirimler ve kısayol düzenleyici | Ctrl+Shift+O, Super+V, Alt+F3, Alt+F2, oklar ve Esc | F düzeninde harfli birleşimler fiziksel konumda kalıyor |
| Hata, silme, çöp boşaltma, kirli belge, süreç, sıfırlama, ekran ve güç onayı | Enter ve Esc, bazı kutularda E/H | Düğmeler arasında görünür seçim yok. Güç menüsünde fiziksel E yanlış onay verebilir |
| Web indirme, gönderme, kayıt ve uyarı, kilit ve güç paneli | Uygulamaya özgü Enter, Esc, E/H veya parola girişi | Ayrı başlık hedefi yok. Bunlar normal pencere düğmeleri değil |
| Pencereler ve sanal masalar | Alt+Tab, Alt+Shift+Tab, Alt+F4, Alt+Ok, Alt+Shift+Ok, Super+Ok, Ctrl+Alt+Ok ve Shift | Çift tıkla büyütme ve geri dönüş, başlıktan Esc ile içeriğe dönüş, bütün uygulamalardan küçültme |
| Simgeler, görev çubuğu, ekran kesiti | Super+D, tam ekran ve pencere görüntüsü | Simge seçme, taşıma ve çalıştırma, ağ durumu, çubuk düğmeleri, Shift+PrintScreen ile alan seçip bırakma |
