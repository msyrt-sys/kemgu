# Dalga 38 mutasyon envanteri

Mutasyonlar geçici kopyalarda, ağsız taşıma testinde veya sahte komutlarla
uygulandı. Aşağıdaki kırmızı sonuçlar kaydedildi. Mutasyonlar geri alındı ve
referans koşumları yeniden doğrulandı.

| Bölüm | Değiştirilen davranış | Ayırt eden denetim |
| --- | --- | --- |
| 1 | KVM başlatıcısından varsayılan `-cpu host` çıkarıldı. | QEMU seçenek testi rc=1. |
| 2 | Konak mimarisi, KVM aygıt erişimi ve TCG zorlama denetimleri ayrı ayrı kaldırıldı. | Üç bağımsız mutasyonda seçim testleri rc=1. |
| 3 | KVM eşiği TCG'ye de uygulandı. | `test_esik` rc=1. |
| 4 | `test_tumu` kopyasına sınıfsız kapı eklendi. | `siniflar.py` eksik üyeliği adlandırdı, rc=1. |
| 5 | Koşucu make çıkış kodu yoksayıldı. | Eşzamanlı takım testi yanlış yeşili yakaladı, rc=1. |
| 6 | SHA-256 denetimi ve Git HEAD denetimi ayrı ayrı kaldırıldı. | Bozuk paket ve farklı commit vakaları rc=1. |
| 7 | Sonuç arşivi açılmadı. | Ağsız taşıma sonucu eksik buldu, rc=1. |
| 8 | Paket bozuldu, commit değişti, bağlantı 255 döndü, süreç SIGKILL ile kesildi, zaman doldu ve make tarifi 99 döndü. | Her vaka kendi tanısıyla kırmızı. Bağlantı kaybında yerel delil raporda kaldı. |
| 9 | Bellek tavanı karşılaştırması kaldırıldı. | Kaynak testi üç iş yerine sekiz iş seçilmesini yakaladı, rc=1. |
| 10 | Kuru kip gerçek paket komutunu çağırdı. | Sahte apt komutu 99 ile durdu. |
| 11 | WSL iç içe sanallaştırma ayarı kapatıldı. | Kılavuz testi rc=1. |
| 12 | KOSUCU ortam değişkeni seçimi ters çevrildi. | Üç make argv vakası rc=1. |
| 13 | Ayrı konakların duvar saatleri birleşik duvar süresine katıldı. | Ölçüm 8 sn yerine 5.004 sn verdi, rc=1. |
| 14 | Yalnız canlılık hatasını yeniden ölçen koşul kaldırıldı. | Doğruluk ve süreç çıkış denetimi rc=1. |
| 15 | NVMe kapısı bölünmüş plandan çıkarıldı. | Küme denetimi eksik kapıyı adıyla gösterdi, rc=1. |
| 16 | Kopyalanan final takım kaydında NVMe tarifinin çıkış kodu 1 yapıldı. | Ölçüm karşılaştırması kırmızı tarifi adıyla reddetti. |

İlk bölünmüş tam koşumdaki dört PS/2 kırmızısı ayrıca gerçek QEMU ile tekrar
ölçüldü. Göreli soket yoluna geçilen kâhin dört kapıda da geçti.


| Ek havuz | Değiştirilen davranış | Ayırt eden denetim |
| --- | --- | --- |
| 1 | ARM TCG aktarımı zorla kapatıldı. | Üç kapı beklenen koşucu konumunda değildi, rc=1. |
| 2 | Geçmiş süre sırası yoksayıldı. | NVMe ve USB beklenen ilk sırada değildi, rc=1. |
| 3 | Ortak kapı önkoşullarını gruplama kaldırıldı. | Çift hedef ataması küme denetimini kırdı. |
