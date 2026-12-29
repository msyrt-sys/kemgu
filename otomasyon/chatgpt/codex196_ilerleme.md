# Dalga 196 · yerel ilerleme

30 Aralık 2026 TSİ. Taban b6747d83c, üstü 4f71b93e6. Paralel koşum ekine
göre tam, geniş ve dayanıklılık takımları entegrasyona ait. Seçiciyi
önce çalıştırmadan inceledim. İlk eşlenmemiş dosya test_tumu, eşlemeyle
ilk üç kapıdan biri ARM şemsiyesi. Ortak tcp.kem tek başına 209 hedef
seçiyor. Paralel ekin 1. maddesi uyarınca yalnız görev kapıları koşuldu.

## 1. Zaman çizgisi

00.19–00.25. calistir_kem_os_arm KVM geçti. 186 işinin üç çiftinde
32 KiB medyanları 7,70 / 0,115 ms, 4 MiB 960,80 / 7,88 ms. Ayrı TCG
koşumunda 24 veri paketi, 2 173 372 ağ komutu. Bağımsız pcap ayrıştırıcı
sağlamaları, sunucu her baytı denetledi. İlk iz okuyucusunda bir kayıt
kayması ilk çağrıyı gizledi. Başlığın arkasına yazıp aynı adresten
okuyunca ilk olay 78/4096 oldu. İkinci izde CNTVCT 11 255 632, bunun
10 302 672'si bildirimden iade görülene kadar. Tık ve WFI sıfır.

## 2. Bekleme ve onay

00.25–00.27. Minshall ile bir tam kesit grubunun son kısa parçası
öncekilerin ACK'sini beklemiyor. Önceki kısa kesit kısmen onaylanırsa
ikinci kısa yazı hâlâ bekliyor. Sıra deliği, ölçekle sıfıra inen
pencere ve önceden hazır onay 25 ms geriye itilmiyor. Beş TCP testi ve
176'nın TCP deneyi geçti. Geçici kopyalarda dört bozma çıkışı 2, 3, 7, 9.
