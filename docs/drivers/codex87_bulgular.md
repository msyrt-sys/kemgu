# Dalga 87 bulguları

## Derleyici

Bu çalışmada en küçük örneğiyle doğrulanmış bir C87-xxx derleyici kusuru
bulunmadı. Derleyici kaynaklarında yerel değişiklik yapılmadı.

## 1.0 için kalan kanıt

1. **H7, kart**. Ürün ve NOP imajı TCG'de aynı toplamı veriyor. Her iki
   imaj da kuyrukta önbelleksiz Normal bellek kullanıyor. Pi 3B üzerinde
   döküm ve seri kayıtlar alınana kadar bariyerlerin etkisi açık.
2. **H5, güç kesintisi**. Kurulum iki GPT kopyasını aynı FLUSH grubuna
   koyuyor. NBD deneyi önbelleğe alınan yazıların FLUSH öncesi kaybolduğu
   modelde eski veya yeni düzeni doğruluyor. Sektörler birbirinden bağımsız
   kalıcılaşırsa aynı garanti ölçülmedi. Sınama yalnız veri bölümü ekliyor,
   yabancı ESP'ye ve önyükleme sırasına dokunmuyor.
3. **H5/H4, 24 saat**. İki saatin son 60 örneği geçti. Gerçek çekirdek
   yığını 1.828.272–2.287.360 bayt arasında dalgalandı. Bu koşunun karar
   sınırı 2.677,58 bayt/tur. Yapay sızıntı sınaması yöntem denetimidir.
   24 saatlik kabul ve fiziksel donanım sonucu açık.

## 1.0 sonrası

Daha geniş GPT girdi düzenleri, ayarlanabilir bölüm boyutu ve yarıda
kalan oturumların otomatik sürdürülmesi bu dalgaya alınmadı.

## Önerilen LOOP metni

Dalga 87, H5 ortak GPT kurulumunda NVMe ve AHCI için altı ret yolunu,
bölüm yazma sınırlarını ve FLUSH kesintilerini doğruladı. H7 Pi kabuğunda
dört çekirdekli ortak kuyruk ve bağımsız sabotaj imajı hazır. H5/H4
QEMU provası 120/120 geçti. Kart deneyi ve 24 saatlik kabul bekliyor. Ek ölçümde ARM bağlantısı 1/50 açılışta başarısız oldu. ESP tanısının düzeltilmiş etkisi %9,632.

## Ek havuz · Dalga 39 ARM bağlantısı

50 bağımsız QEMU/KVM açılışının **birinde hata** (%2), toplam 100
aktarımın 99'unda başarı. 4865 için 50/50, 4867 için 49/50. Her başarılı
açılışta iki ayrı 8 MiB gövdeyi konuk bayt bayt denetledi. Başarılı
açılışların medyanı 4,176 sn. Hata yeniden denenmedi. Sonuç rc 1.

`calistir_kem_os_arm` ardından `dalga39_https_olcum.py` ARM yolundaki
derleme ve iki 127.0.0.1 sunucusu korundu. Aynı konuk imajıyla sıralı
50 ayrı QEMU süreci başlatıldı. Her birinde
`-object filter-dump,id=iz,netdev=n0,file=…` ile ayrı kayıt alındı.
[Tüm açılışların sonuçları ve PCAP özetleri](codex87/arm50.jsonl)
diskteki 50 dosyayla karşılaştırıldı. Tam kayıtlar yerel
`build/https87-7b505kxg/` dizininde, toplam 853 MiB.

48. açılışın [seri kaydı](codex87/48-seri.txt) ve [ikinci akışın tamamı](codex87/48-444.pcap)
aynı koşudan. Bu PCAP, özgün dosya başlığı ve yalnız 49154 ↔ 444 akışının
üç paketinden oluşuyor. 0 µs SYN, 9 µs SYN-ACK, 44 µs ACK. Sonrasında
veri veya RST yok. 47 ve 49. açılışlarda ise ilk 238 bayt sırasıyla
21.934 ve 19.519 µs sonra konuktan çıktı. 50 açılışta iki portun her
birinde 50 SYN ve 50 SYN-ACK var, RST yok.

`runtime/kem_ag_arm.kem` içinde `atls_bagla`, `atls_tcp_adim` başarısızsa
bağlantı hatası döndürüyor. Paket izi [C84-004](codex84_bulgular.md)
gözlemiyle uyumlu. Bu imajda TX tamamlanma sayacı ölçülmediği için
neden kesinleşmedi. 48. açılışın tam PCAP SHA-256 değeri
`51724b02c44c35e788231978c14211e39978a347d90860f8077906899ae9a68a`.

## Ek havuz · ESP tanısı ve ilk istem

Dalga 46 yöntemiyle yedi kapalı/açık çift. Başlangıç sırası her çiftte
değişti. Aynı EFI ve ölçüm ELF'i kullanıldı. Geçici çekirdek her çağrının
TSC farkını bellekte tuttu ve beş sonucu ilk istemden hemen önce yazdı.
Her açılışta ilk istemde ESP bağımsız FAT okuyucusuyla incelendi.
DONANIM.TXT ve GUNLUK.TXT yalnız tanı açıkken vardı ve ikisi de doluydu.
[Ham sürelerde](codex87/esp14.json) ilk dizi kapalı, ikincisi açık.
Tüm değerler milisaniye. Son sütun çift farklarının medyanı.

| Ölçüm | Kapalı | Açık | Fark |
|---|---:|---:|---:|
| QEMU başlangıcı → ilk istem | 4985,08 | 5519,55 | 220,89 |
| EFI devri → ilk istem | 546,44 | 1004,65 | 463,43 |
| Aşama kayıtları 11–13 toplamı | 3,19 | 193,27 | 190,87 |
| 11 NVMe | 0,00 | 85,10 | 85,10 |
| 12 ağ | 1,51 | 55,28 | 53,66 |
| 13 ses | 1,62 | 52,96 | 51,17 |
| Donanım raporu | 1,17 | 148,06 | 145,96 |
| 14 son günlük | 1,49 | 52,01 | 50,44 |

Ortak EFI öncesi 4264,77 ms. Ham eş çift etkisi %4,169. Dalga 46'nın
ortak EFI süresine dayalı hesabı %9,632, **%5 kapısı kırmızı**.
Son günlük tek başına %1,048. En büyük ölçülmüş ek maliyet 11–13
kayıtlarında. Kapalı durumda 11. aşamanın çağrısı yapılmıyor.
Satırların medyanları toplanarak bütün açılış süresi türetilemez.
