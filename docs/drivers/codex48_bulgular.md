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

## C47-004 — AC97 DMA bitişi ve WAV çıkışı ayrı zamanlarda tamamlanıyordu

Dalga 47'nin kısa AC97 WAV kaydı toplam 3.786 çerçeve içeriyordu.
Bu kayıtta 3.659 etkin çerçeve vardı. Olağan iki alarmın her biri
48 kHz'de 2.160 çerçeve ve 2.088 etkin çerçeve üretir. Kısa kayıt,
iki tam ton için yetersizdi.

Farklı frekanslarda iki 45 ms tonu, aynı AC97 tek seferlik oynatma
yolunda üç QEMU ses zamanlayıcısıyla çaldım. Her çağrıda PCM çıkış
tanımlayıcısı 4.320 adet 16 bit örnek taşıdı. Konuk bitişte PICB=0,
CIV=0 ve durum=15 okudu. QEMU ses izinde ölçülen aralıklar 2, 10 ve
20 ms idi. İlk tonun konukta DMA bitiş süresi bu aralıklarda yaklaşık
26, 40 ve 60 ms oldu. QEMU çıkışında ise iki ton için şu toplamlar
ölçüldü.

| Ses zamanlayıcısı | `kemgu` WAV | `codegen` WAV |
| ---: | ---: | ---: |
| 2 ms | 3.449 | 3.485 |
| 10 ms | 3.846 | 3.849 |
| 20 ms | 4.320 | 4.320 |

DMA tamamlandıktan sonra akış sıfırlandığında WAV çıkışındaki PCM
kuyruğunun bir kısmı kaybolabiliyordu. Sonuna 1.024 sessiz çerçeve
eklenince üç aralığın tamamında her iki ton son örneğine kadar
kaydedildi. Konuk DMA durumunun son değerleri aynıydı ve çıkışta
4.158 etkin çerçeve ölçüldü. İki deney tonunun frekansları 800 ve
1.000 Hz olduğu için sıfır geçişlerinin toplamı alarm çiftinden
farklıdır. Ham ölçüm `build/d48a/{taban,kuyruk}.log` altında.

İki farklı kâhin hatası da yüklü tabanda görüldü. HDA'nın iki tam tonu
arasındaki 3.573 sessiz çerçeve eski 4.096 çerçeve ayrımından kısaydı.
AC97'nin iki tam tonu arasındaki 1.024 sessiz çerçeve ise eski toplam
etkin aralık tavanını aştı. Yeni kâhin aradaki sessizliğin uzunluğuna
bağlanmadan her tonun 2.160 çerçevesini bağımsız sinüsle karşılaştırıyor.

AC97 düzeltmesiyle yapılan ilk 30 yüklü tur, ayrı bir HDA kısalmasını da
ortaya çıkardı. Varsayılan HDA zamanlayıcısı ile kimi WAV kayıtlarında
bir alarm yalnızca 1.793 veya 1.891 çerçeve içeriyordu. Karşılaştırma
deneylerinde `hda-output,use-timer=off` ile veri aktarımını doğrudan
WAV arka ucu ilerletti. Bu ayardaki 30 eşli kapı tam ton kâhininden
geçti. Varsayılan zamanlayıcı altındaki nadir kısalmanın hangi QEMU
geri çağrısında başladığı doğrulanamadı.

## C47-001 — ARM64 bilet devri iki host CPU'sunda yavaşladı

Spark'ta KVM/GICv3 ile sekiz vCPU, iki dolu host CPU'suna sabitlendi.
Yeniden koşu yapmadan her derleyiciyle 50 ölçüm alındı. C derleyicisinin
7, self derleyicinin 5 koşusu süre sınırına ulaştı. Dokuz eşli turun
en az bir tarafı kırmızıydı. Bütün kırmızılarda konuk toplamı ile
çekirdek başına yazım toplamı aynıydı.

37. turun self koşusunda sayaç 1. saniyede 214, 10. saniyede 2.221,
20 saniye sınırında 5.027 idi. Bilet kuyruğunda sekiz istek vardı ve
her saniyelik örnekte kilit sahibi alanı boştu. Sıradaki vCPU'ya bilet
devri ilerliyordu. Host `schedstat` ölçümünde bu turdaki vCPU'ların
çalışma süresi 10–17 ms aralığındaydı. İki host CPU'suna sabit bilet
sırası, sanal işlemcilerin konakta tekrar sıraya girmesine bağlı olduğu
için iş oranı düştü. Aynı derlenmiş imajlar sekiz host CPU'suna
sabitlenince her derleyicide beş turun tamamında 16.384 iş ve FIFO
doğrulandı. En yavaş sekiz CPU turu 6,653 saniye sürdü.

## C47-013 — Kabuk bölgesinde tur başına 240 bayt

QMP ile karışık yükün her adımı ölçüldü. Dört turluk tabanda iki
derleyicide de aynı eğim görüldü. Geçici LLVM ölçümünden çağrı
adresleriyle eşleştirilen ikinci turun tahsisleri, RAMFS yazımında
dört 32 baytlık dizi başlığı ve 16 baytlık çerçeve dizisi, RAMFS
silmede bir 32 baytlık başlık ve 16 bayta hizalanmış üç metin
kopyası gösterdi. İndirme ile temizlik ayrı süreçlerdi.
`build/d48b/iz/olcum.log` çağrı yeri ölçümünü içeriyor.
