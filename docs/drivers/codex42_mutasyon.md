# Dalga 42 mutasyon envanteri

Her QEMU satırında değiştirilen kod C ve öz derleyiciyle derlendi. Pozitif ve negatif senaryolar temiz kaynakla çalıştı. Günlükler `build/dalga42/` altında tutuldu.

| Bölüm | Kapı | Değiştirilen davranış | Denetimin yakaladığı fark | Mutasyon günlüğü |
| --- | --- | --- | --- | --- |
| 1 | `dalga42-odak` | Alt+Tab seçim indeksi sıfıra sabitlendi | İlk geçişte seçim şeridinin rengi değişmedi | `mut1.log` |
| 2 | `dalga42-islemler` | Çift tıklama zamanı sıfırlandı | Hızlı çift tıklama pencereyi büyütmedi | `mut2-tik.log` |
| 3 | `dalga42-cizim` | Eski pencere alanı hasar listesine eklenmedi | Sürüklemeden sonra eski çerçevenin pikselleri kaldı | `mut3.log` |
| 4 | `dalga42-acilis` | Kapanış isteği biti değiştirildi | Seri komuttan sonra grafik masaüstü kapanmadı | `mut4.log` |
| 5 | `dalga42-cubuk` | Odaktaki görev düğmesinin küçültme işlemi atlandı | Düğme rengi ve yeni odak beklenen kareyle eşleşmedi | `mut5.log` |
| 6 | `dalga42-menu` | Aşağı tuşuyla menü seçimi ilerletilmedi | Seçim rengi başka satıra geçmedi | `bolum6/mut-menu-{kemgu,codegen}.log` |
| 7 | `dalga42-duvar` | Simge çift tıklaması atlandı | Belge kısayolu görüntüleyiciyi açmadı | `mut7.log` |
| 8 | `dalga42-ssh` | Terminal boyutu çocuğa bildirilmedi | OpenSSH PTY 42×12'ye geçmedi | `mut8-{c,oz}.log` |
| 9 | `dalga42-dosyalar` | Dosya çift tıklaması etkisiz bırakıldı | Görüntüleyici başlığı oluşmadı | `mut9-{c,oz}.log` |
| 10 | `dalga42-belgeler` | Başarılı kaydetmenin dönüş değeri hata yapıldı | Kaydetme durum satırı değişti | `mut10-{c,oz}.log` |
| 11 | `dalga42-pano` | Düzenleyiciden ortak panoya aktarım atlandı | Terminale eski içerik yapıştırıldı | `bolum11-mut.log` |
| 12 | `dalga42-surukle` | Bırakılan dosyanın yolu boşaltıldı | Düzenleyicide beklenen ilk belge satırı eksikti | `bolum12-mut.log` |
| 13 | `dalga42-bildirim` | Bildirim metni boşaltıldı | HTTPS indirmesinden sonra beklenen PSF pikselleri eksikti | `bolum13-mut.log` |
| 14 | `dalga42-erisim` | F2 ölçeği 1x'te bıraktı | 2x PSF harfleriyle karşılaştırma başarısız oldu | `bolum14-mut.log` |
| 15 | `dalga42-saglamlik` | Hatalı pencerenin kapatılması atlandı, ayrı deneyde panoya kopyalamada her glif için tahsis geri getirildi | Açık pencere ve yanlış odak yakalandı, bellek deneyinde kalıcı bayt sayısı arttı | `bolum15-vt-mut.log`, `bolum15-bellek-mut-son.log` |
| 16 | `dalga42-arm` | RAMFB oturumunun pencere denetimleri kapatıldı | Pencere çerçevesi ve düğme pikselleri beklenen desenden ayrıldı | `bolum16-mut-{kemgu,codegen}.log` |
| 17 | `dalga42-kilavuz` | Önyükleme dizininde Masaüstü kimliği değiştirildi | `kilavuz konu masaustu` komutu beklenen başlığı ve gövdeyi vermedi | `bolum17-mut.log` |
| 18 | `dalga42-cizim` | Yerel piksel çağrısı dikdörtgeni aktarmadan başarı döndürdü | Pencere ve arka plan ilk QMP karesinde eksikti | `bolum18-cizim-mut.log` |
| Ek 1 | `dalga42-dose` | Döşeme geçersiz pencere kimliğine yönlendirildi | Sol yarım ekranın ilk pencere kenarı eksikti | `ek1-mut.log` |
| Ek 2 | `dalga42-takvim` | Saat tıklaması takvim eylemini üretmedi | İlk yıl ve ay satırının PSF pikselleri eksikti | `ek2-mut.log` |
| Ek 3 | `dalga42-uygulamalar` | Hesap makinesi sonuca 1 ekledi | İşlem önceliği örneğindeki `= 10` satırı eşleşmedi | `ek3-mut.log` |
| Ek 4 | `dalga42-ekran-goruntusu` | PNG satırları dikey olarak ters sırada okundu | Geçerli PNG ilk pencere ve duvar karesiyle piksel düzeyinde eşleşmedi | `ek4-mut.log` |

[İlerleme ve kapı sonuçları](codex42_ilerleme.md)
