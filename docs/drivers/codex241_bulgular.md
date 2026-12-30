# Dalga 241 · PC kaynakları, disk ve konak ölçümleri
GPT, MBR ve on açılışta toplam 1.000 çocuk süreci geçti.
Diskte 22 yazma ölçüldü. 21 güç kesintisinin tümünde dosya sistemi temiz kaldı.
HIZ174, 175, 180, 187, 195 ve Belge154 geçti. Yeni kapıda 10 sınama var.
Konak kapısını P010 iletisinin üç cümlesi engelliyor. [C241-001](codex241_yamalar/C241-001.md) düzeltmeyi gösteriyor.

## Önce ve sonra

Taban `h0/k119-onar` (f88e6c9c5), görev 1631bc81f. Aşağıdaki adların
önüne `calistir_` gelir. Süreler paylaşımlı aarch64 konakta geçen
süredir. Hız kazancı çıkarılmadı. PC ölçümleri x86_64 TCG ve OVMF ile alındı.

| Kapı | Kök ve tür | Ölçüm ve karşı deney |
| --- | --- | --- |
| `bm_x86_donanim` | Sınama 1–9 süzgeciyle UART'ı atıyordu. Çekirdek 78. vektöre 10 kimliğini kaydediyor. | QMP'deki 32 baytlık dolu kayıtlar disk raporuyla karşılaştırıldı. GPT ve MBR geçti. MBR'de erken raporun 65 istisnası korundu. Eksik, yinelenmiş, yanlış kimlikli ve aralık dışı kayıtlar reddedildi. |
| `bm_x86_kaynak_cocuk_bolum_1` | Sınama, toplanan çocuğun 3.594 çerçevesini hemen boş sayıyordu. 839b3ee3f ile ayırıcı bir blok saklıyor. | İlk ölçümde 41.185 yerine 37.591 boştu. 1–5 açılışlarında her canlı çocuğun CR3 adresi okundu. Toplamadan sonra aynı adres, tam boy ve boş çerçeve toplamı doğrulandı. |
| `bm_x86_kaynak_cocuk_bolum_6` | Aynı sıcak blok beklentisi. | 6–10 açılışları da geçti. Her açılışta 100 çocuk, 99 yeniden kullanım, kabuğa dönünce ilk boş sayı ve boş önbellek, toplam 201 ham ölçüm. Gerçek QEMU okumasında yalnız adresi 4.096 artırınca 100.335.616 ile 100.331.520 farkı yakalandı. |
| `bm_x86_disk` | Sınama kesintisiz ölçümün seri iletilerini kapanışa katmıyor, ilk yazıyı kaçırabiliyordu. | Başlangıç komuttan önce, bitiş yazı bittiğinde ölçüldü. Başarıyla çıkış ve kabuk istemi ayrıca bekleniyor. Yanlış çıkış, erken bitiş, eksik veya çift istem ve geç sayaç okuması reddedildi. |
| `surucu_konak` | İlk tarama 743 sn, HIZ175, HIZ180, HIZ187 ve Tanı136 kırmızı. İlk üçü sınama, sonuncusu ürün metni. | Üç ölçüm de düzeldi. Tanı136 tek ihlal buluyor. P010'un iki cümle sınırı ve derleyici kaynağı korundu. |
| `hiz174` | Sınama fd modelinde iki FAT iz yordamı eksikti. T002 konumları 424/9 ve 429/21. | Önbelleksiz model ısıtma ve kaydı sırayla arıyor. İkisinden birini kaldırınca dört yazım biçimi de 6 verdi, süreç çıkışı 24. |
| `hiz175` | Sınama aralık dışı anahtarda hep bir bölme bekliyordu. İkinin kuvvetlerinde maske var. | Bulma, ekleme ve silmede 128, 512, 1.280 için sırasıyla 0, 0, 1 bölme. 17 modül geçti. Geçici kopyada maske kapatılınca tablo özeti aynı kaldı, yalnız üç işlem kırmızı oldu. |
| `hiz180` | Sınama sabit dalları saymıyor, maskede de bölme arıyordu. | 128, 256, 512, 1.024, 1.280 boylarında 1 ve 2 için 4n+11 ve 4n+15, dolu tabloya eklemede 10n+6 ve kalan yolunda 10n+9 ölçüldü. Bir dal fazlası reddedildi. Maskesiz kopyada 4–8 kırmızı oldu. |
| `hiz187` | Sınama yalnız 16 bayt sayıyordu. Ayraç yolunun kapanması çıktıyı değiştirmiyordu. Sabit regex bozması üç yere uyuyordu. | 4.096 baytı okurken 64×64, yazarken 256×16. Ayraç dizini atlanınca 5.211 yerine 5.643 bakış. Tek atama bozulunca Pike 0'dan 7'ye çıktı. 15 bozma yakalandı. |
| `hiz195` | Bildirilen eski regex metni bu tabanda yeniden üretilemedi. | Dokuz hedefin her biri bir kez bulundu ve bozulunca kırmızı oldu. 502.500 girdi × 6 iş eşit, 11 LLVM sınırı geçti. Regex 18.257 / 29.000. 25 bit bozması yakalandı. Kaynağı değiştirmeye gerek kalmadı. |
| `belge154` | Belge dizininde atölye eksikti. Sınama ortak okuyucunun seçeneklerini bilmiyordu. | Bir bağlantı ve altı `--dosya` hatası sıfıra indi. Yalnız atölye için okuyucu kaynak alınıyor. 26 bozma yakalandı. Bağlantıyı silme ve `--doysa` da sınandı. |
| `onarim241` | Yeni gerileme kapısı. | 30 sn sınırında beş kaynak, disk ve belge sınaması ile beş ölçüm sınaması. Bellekte on ayrı kural bozması da beklenen sınamaları düşürdü. |

## Diskte örnekleme

20 yazma/sn sınırıyla ve sınırsız ayrı izlerde yazı sayısı 32'den 54'e,
sektör sayısı 36'dan 123'e çıktı. Kabuğa dönüşte 57 ve 126 görüldü.
Son üç istek kesme noktası seçimine katılmıyor. 20 yazma/sn izinde
dördüncü istek 64 sektör taşıdı. İstek ve sektör sayıları ayrı tutuldu.

23015 tohumu ile 20 kesim ve FAT kopyalarının ayrıştığı bir ek kesim
248,361 sn sürdü. Altı eski ve 15 yeni dosya kaldı. Kardeş dosya,
ESP özeti ve fsck denetimleri geçti. Hedef alt sınırdır. İlk istekler iki yoklama
arasında tamamlanabiliyor. 2 hedefinde bir kez 3, bir kez 2 okundu.
Ayrışma doğrudan imajdan doğrulandı. SATA, NVMe ve USB'de 64 MiB yazma
ve okuma özetleri eşleşti. Konakta mdir yoktu, uzun ad denetiminde
kapının mevcut `fsck.fat -nl` yolu çalıştı.

## Ek turlar ve kalanlar

En uzun üç işten disk, çocuk ve konak için aynı sınır durumları iki kez
tekrarlandı. Her disk turunda yeniden 22 istek ölçüldü, erken kesim,
20. istek ve FAT ayrışması temiz çıktı. Çocuk turları sırasıyla 1 ve 6.
açılışta 201'er kayıt üretti. Her konak turunda HIZ174, 175, 180, 187 ve
Onarım241 geçti.

| Tur | Disk, sn | Çocuk, sn | Konak alt kümesi, sn |
| --- | ---: | ---: | ---: |
| 2 | 43,66 | 19,69 | 16,12 |
| 3 | 44,54 | 11,89 | 14,42 |

Yeni kullanıcı belgesi eklenmedi. Dizin ve atölye, Dalga 154 ve 234
envanterlerinde zaten kayıtlı. Bu yüzden Dalga 241 envanterinde başlık
var, yinelenen kayıt yok. [İlerleme notu](../../otomasyon/chatgpt/codex241_ilerleme.md)
komutların ve kapanış denetimlerinin sonuçlarını içeriyor.
