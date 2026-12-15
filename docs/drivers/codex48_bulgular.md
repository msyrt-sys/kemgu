# Codex Dalga 48 bulguları

## C47-003 — HTTP kapanışının ölçümü

Dalga 47'nin onuncu bölüm koşusundaki `/son` yanıtı 114, 1.440 ve
367 baytlık kesitlerle geldi. İlk sıra numarasından başlayan 1.440
baytlık yeniden iletimler GET'ten 1,188, 4,185 ve 10,178 saniye sonra
görüldü. Konuk bu aralıkta ACK veya FIN yayımlamadı. Son ARP sorgusu
ve yanıtı GET'ten 6,795 saniye önceydi. ARP girdisinin 30 saniyelik
ömrü, bu kayıttaki durmayı tek başına açıklamıyor.

Önceki hatalı kayıtta `/son` yanıtının 1.921 baytının tümü konukça
onaylandı. Bu akışta yeniden iletilen örtüşen kesit görülmedi ve FIN
gönderilmedi. Üç başarılı yüklü Dalga 47 tekrarında konuk FIN'i
GET'ten 81–82 ms sonra gönderdi. İki kırmızının paket düzeyinde
farklı şekilleri var. Kesme, DMA ve TCP durumu eşzamanlı olarak
ölçülmeden bu kayıtlardan tek bir ortak kök çıkarılamıyor.

Her iki kırmızı kayıtta da son akıştan önceki 27 TCP akışında iki
yönde FIN görüldü. `/devam-yanlis` akışının son paketi `/son` SYN'inden
yaklaşık 1,37 saniye önce çıktı. Bu akış dört saniyelik `TIME_WAIT`
süresinde açık yuva sayısına girebilir. Süresi dolmuş ikinci yuvanın
kalması, yalnızca `/son` yanıtındaki bir RX kaybıyla açıklanamıyor.

Kapanış ölçümündeki `ag_tcp_yuva_sayisi` simgesi iki bağlanmış ELF'te
de bir bayt genişliğindeydi. LLVM, 8/32 seçimli değişkeni bayrağa
indirgemişti. Önceki ölçüm bu simgeyi dört bayt olarak okuyup 0
gördüğünde yuvaları okumayı bırakıyordu. Yeni ölçüm, ayrılmış ana ve
ek tablo adreslerini kullanıyor. FIN isteğini kaldıran mutasyonla
iki derleyicide de sekiz yuvalı tablodaki dört açık akış, konak pcap
kaydındaki portlar ve sıra numaralarıyla eşleşti.

## C48-001 — Kesmesiz PS/2 beklemesinde ağ ilerlemiyordu

Gerçek QEMU konuğunda USB klavye olmadan ve PS/2 kesmeleri açılmadan
iki aralıklı indirme kapatıldı. Önceki kabuk, tuş beklerken ağ
yoklamasını yapmıyordu. Her iki derleyicide 18 saniye sonunda iki açık
TCP yuvası ve dört tamamlanmış RX tanımlayıcısı kaldı. LAPIC periyodik
zamanlayıcısı ve ağ kesmeleri çalışıyordu. Bir yuva `TIME_WAIT`, diğeri
`FIN_WAIT_1` durumundaydı. Konak son bağlantının iki yöndeki FIN'lerini
gördü.

Kabuk, sonraki PS/2 yoklamasından önce ağ halkasını işler. Aynı konuk
deneyi iki derleyicide de yuvaların iadesini ve iki akışın iki yönde
FIN içermesini doğruladı. Eski kabukla mutasyon iki derleyicide aynı
kapanış süresinde yeniden kırmızı verdi.

Bu deney kesmesiz PS/2 yolundaki kusuru doğruluyor. Dalga 47'nin USB
klavyeli koşusundaki son akışta konuk FIN'i telde görünmedi. O
koşudaki klavye kipi ve RX durumu kaydedilmediğinden iki olayın ortak
kökü doğrulanmadı.
