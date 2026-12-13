# Dalga 41 mutasyon envanteri

Her satırda temiz kaynağın sonucu ve değiştirilen davranışın hangi denetimde yakalandığı ilerleme kaydındaki günlüklerle eşleşir. C ve Öz sütunu mutasyonun derlendiği derleyiciyi gösterir.

| Bölüm | Kapı | Enjekte edilen hata | Kâhinin gözlemi | Derleyici |
| --- | --- | --- | --- | --- |
| 1 | `dalga41-kur` | Ham sistem ELF girişinin ilk baytı sıfırlandı | Bağımsız sistem bölümü karşılaştırması başarısız oldu | C |
| 2 | `dalga41-kur-saglamlik` | İlk kalıcı kurulum kaydı sıfırlandı | QMP kesintisinden sonra kayıt imzası ve CRC bulunamadı | C |
| 3 | `dalga41-kur` | UEFI `BootOrder` yazımı atlandı | Konuk kabuğu açıldı, OVMF sıra kaydı eksikti | C |
| 4 | `dalga41-ayarlar` | Yinelenen ayar anahtarı kabul edildi | Ayrıştırıcı denetimi çıkış 4 verdi | C |
| 5 | `dalga41-kalici` | Dosya verisine bir bayt eklendi | Yeniden açılış sonrasında SHA-256 değişti | C |
| 6 | `dalga41-guc-kes` | Etkin FAT günlüğü yeniden oynatılmadı | İki FAT ayrıştı ve 25 sahipsiz küme bulundu | C, Öz |
| 7 | `dalga41-ayar-duzenle` | Değerler kaydedildi ve canlı uygulama atlandı | Beklenen `EKRAN 800x600` çıktısı gelmedi | C |
| 8 | `dalga41-paket` | Sistem imajındaki SHA-256 farkına izin verildi | Değiştirilen ilk imaj çıkış 4 verdi | C |
| 9 | `dalga41-guncelle` | İmaj aktarımından sonra B açılış sektörü sıfırlandı | Bağımsız sektör okuyucusu açılış kaydını bulamadı | C |
| 10 | `dalga41-ab` | EFI deneme sayısını azaltmadı | İlk başarısız açılış sonrası sayaç yanlış kaldı | UEFI C |
| 11 | `dalga41-oturum` | Ayarlar penceresi geri yüklenmedi | İlk yeniden açılışta pencere pikselleri eksikti | C, Öz |
| 12 | `dalga41-durum` | Disk kullanımı yüzde 99'a sabitlendi | Görüntü ve bağımsız FAT sayımı arasındaki fark yakalandı | C, Öz |
| 13 | `dalga41-kapanis` | Açık süreçleri kapatma adımı atlandı | S5 anında 3.594 çerçeve eksikti | C |
| 14 | `dalga41-uzun` | FAT okuması yapılmadan başarı çıktısı üretildi | QMP aktarım sayacı beklenen disk okumalarını görmedi | C, Öz |
| 15 | `dalga41-bosta` | QMP ile konuk duraklatıldı | İlk gerçek zaman örneği `running=False` gördü | C, Öz |
| 16 | `lint` | AHCI örneği `kur sata99` yapıldı | Örnek hiçbir QEMU girdisiyle eşleşmedi | Python |
| Ek 1 | `dalga41-sifreli-kur` | Açık FAT32 geometrisi bir sektör kısaltıldı | Konakta çözülen BPB boyutu bölüm geometrisinden farklıydı | C |
| Ek 2 | `dalga41-ag-kur` | RAM kurulum kaynağı bağlama ad alanına yayımlanmadı | TFTP ile açılan konuk için kurulum kaynağı bulunamadı | C |
| Ek 3 | `dalga41-kanal` | Çalışan sürümle eşit aday yeni sürüm sayıldı | Aynı sürüm için beklenen çıktı gelmedi | C |
| Ek 4 | `dalga41-yedek` | Ayarlar ağacı ZIP dışında bırakıldı | Konak arşiv okuyucusu `ayarlar/sistem.cfg` üyesini bulamadı | C |

Hedefleri `make -f tests/drivers/Makefile.drivers <kapı>` ile çalıştırın. Ham günlükler `build/dalga41/` altındadır. [İlerleme kaydı](codex41_ilerleme.md)
