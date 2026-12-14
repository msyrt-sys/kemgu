# Dalga 43 mutasyon envanteri

Her satır, değiştirilmiş kaynakla çalışan kapıyı ve beklenen başarısızlığı kaydeder. Ham günlükler `build/dalga43/` altında, ekran örnekleri `dalga43_ekranlar/` altında saklanır. Ekran örnekleri kâhine girdi olarak verilmez.

| Bölüm | Kapı | Mutasyon | Kâhinin gözlemi | Ham günlük |
| --- | --- | --- | --- | --- |
| 1 | `dalga43-profil` | Sunum sayacını sıfırla | Dört aşamadan biri ilk karede sıfır | `profil-mut.log` |
| 2 | `dalga42-cizim` | Dolguda tek kalan pikseli atla | Sağ kenarda (510, 128) eski renk | `cizim-mut.log` |
| 3 | `dalga43-profil` | Piksel yazımına bölge çağrısını döndür ve ayrı deneyde glif bitini tersle | Öz IR'da bölge çağrısı ve iki derleyicide (72, 68) piksel farkı | `asamalar-mut-bolge.log`, `asamalar-mut-glif.log` |
| 4 | `dalga43-yuk` | ELF bölgesini bırakma ve ayrı deneyde ikinci şeridi yanlış adrese sun | Canlı çekirdek yığını artar ve kompozit farkı görülür | `yuk-mut.log`, `yuk-serit-mut.log` |
| 5 | `dalga43-baski` | Bellek bildirimi bitini kaldır | Tahsis reddedilir ve beklenen bildirim görünmez | `baski-mut.log` |
| 6 | `dalga43-cokme` | Yanlış pencereyi kapat ve ayrı deneyde başlatma bölgesini bırakma | Odak değişir ve canlı yığın 65.616 bayt artar | `cokme-mut-son.log`, `cokme-bolge-mut.log` |
| 7 | `dalga43-ayarlar` | Görünüm ayarını diske yazma | Bellekteki önizleme geçer ve FAT kaydı bulunamaz | `ayar-mut.log` |
| 8 | `dalga43-oturum` | CRC32 karşılaştırmasını kaldır | Bozuk oturum varsayılan pencereyi açmaz | `oturum-mut.log` |
| 9 | `dalga43-cop` | Özgün dosyayı kaldırma | Geri alırken aynı adlı kaynak kalır | `cop-mut.log` |
| 10 | `dalga43-gop` | Pencereleri ve görev çubuğunu yeniden yerleştirme | 1920×1080 kipinde görev çubuğu kenarı (8, 1056) eksik | `gop-mut.log` |
| 11 | `dalga43-tarayici` | Geçmiş konumunu sabitle | Geri tıklaması önceki bağlantı satırını getirmez | `tarayici-mut.log` |
| 12 | `dalga43-galeri` | Yakınlaştırma genişliğini sabitle | (88, 228) pikselinde resim yerine pencere zemini | `galeri-mut.log` |
| 13 | `dalga43-gorev` | CPU grafiğinde bellek serisini çiz | (355, 352) pikselinde CPU rengi eksik | `gorev-mut2.log` |
| 14 | `dalga43-arama` | İçerik eşlemesini her blokta sıfırla | Okuma sınırındaki tek sonuç kaybolur | `arama-mut.log` |
| 15 | `dalga43-envanter` | 14. bölümün satırını kaldır | Sıralı bölüm denetimi eksik kaydı bildirir | `envanter-mut.log` |
| 16 | `dalga43-arm` | RAMFB oturum okuyucusundan CRC32 karşılaştırmasını kaldır | Bozuk kayıtta güvenli terminalin (72, 92) pikseli görünmez | `arm-mut-guncel.log` |
| 17 | `dalga43-kilavuz` | Konuk kılavuz verisinde 1024×768 kipini 1024×760 yap | İlk ayarlar konusunun çıktısı Markdown'dan üretilen metinden ayrılır | `kilavuz-mut2.log` |
| 18 | `dalga43-profil` | Önceki pencere konumunu hasar alanına ekleme | İlk sürükleme karesinde (176, 120) pikselinde eski kenar kalır | `teslim-mut.log` |
| Ek 1 | `dalga43-etkiler` | Kaydedilen gölge ayarını bileştiricide yok say | (642, 160) pikselinde gölge yerine aydınlık zemin kalır | `etkiler-mut.log` |
| Ek 2 | `dalga43-kisayol` | Kısayol çakışma denetimini kaldır | Çakışan Alt+D kabul edilir ve (32, 112) piksel alanında uyarı bulunmaz | `kisayol-mut2.log` |
| Ek 3 | `dalga43-bildirim` | Gösterilen bildirimi geçmişe ekleme | Son USB bildiriminin (32, 48) piksel alanı boş kalır | `bildirim-mut.log` |
| Ek 4 | `dalga43-kilit` | Başarılı parola doğrulamasından sonra kilidi kapatma | Test parolası onaylandıktan sonra önceki terminal satırı (72, 108) geri gelmez | `kilit-mut2.log` |
