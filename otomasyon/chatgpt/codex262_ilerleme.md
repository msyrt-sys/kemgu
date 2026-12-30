# Dalga 262 ilerlemesi

30 Aralık 2026 TSİ, başlangıç 22.31. Dal codex/dalga262, h0/k120
520de9d51, görev 7f2e60023. Yerel günlükler build/d262 altında.
Paralel ek gereği make -j1, tek QEMU, test_secili seçim önizlemesi
ve hedefli kapılar. Tam, geniş ve dayanıklılık takımları yok.

## 1. Davranış tabanı · 22.33

calistir_kem_os_arm ve calistir_kabuk259 geçti. Günlük 40/40 iki
tarafta, tuşlar ARM 3/3 ve PC 26/26. Yeni ortak dizide ARM 5/15,
PC 15/15, karşılaştırma rc=1. Tuşlar CR ile gönderildi. Yankı
ilk LF'de ayrıldı, Ctrl+C işaretinden sonra 130 ayrıca okundu.

| Girdi | ARM64 | x86_64 |
|---|---|---|
| Türkçe giriş, iki geçmiş tohumu, iptal, durum | 5/5 | 5/5 |
| Yukarı, Ctrl+R ile eski eş, aşağıyla taslak | bilinmeyen komut × 2, taslak[A[B | 3/3 |
| Tab ile ech, veri/ren, veri/ç | bilinmeyen komut, bulunamadi × 2 | 3/3 |
| DEL, ortaya ekle, ileri sil, Ctrl+K | tek C5 kaldı, kaçışlar metne girdi | 4/4 |

Kaynakta ARM 4095 bayt, PC 1024 kod noktası ve 64 komut.
PC tek satırı temizliyor, önceki fiziksel satıra çıkmıyor.

## 2. Geçmiş · 22.36

Ortak seri çözümleme, arama ve numaralı geçmiş. İlk dizide ARM
12/15, PC 15/15. Kalan üç fark Tab. calistir_kem_os_arm geçti.
Üç Tab dışındaki genişletilmiş dizide iki mimari 92/92. Gerçek
ARM girdisinde yukarıyı aşağıya çevirdim, ikinci Ctrl+R'yi ve
taslağa dönüşü kaldırdım, !65 ve !1 yerine !64 ve !2 gönderdim.
Beş ek ret, rc=1. Deneme build altında. Seçici 1 ve 2'de test_tumu.

## 3. Tamamlama · 22.39

calistir_kem_os_arm ve iki gerçek konuk, önce 95/95 sonra 103/103
(10,10 sn). Aynı FAT adları, ÇI → çığ.txt, sonek, dizin, takma ad,
geçmiş komutu ve son boru aşamasında kurulu grep. Sekiz ARM girdisinde
Tab kaldırıldığında 95/103, rc=1. Seçici test_tumu.

## 4. UTF-8 ve sarma · 22.42

İki konukta 121/121 (13,06 sn), ardından kabuk259 (16,02 sn).
calistir_kem_os_arm geçti. 80 ve 32 sütunda hücre ve imleç
kâhini, bozuk ve yarım kod, dört baytlı silme. Silme ve ekleme
tuşlarının kaldırılması beş ayrı yanıtı bozdu. ARM yankısında
iki satır yukarı yerine bir satır yukarı komutu hücreleri bozdu,
rc=1. İlk bayt sayımları build/d262/sarma ve s4 içinde eşit.

## 5. Eşlik ve oturumlar · 22.45

İki mimaride de 121 yanıt, iki arama görünümü, 10 satırın hücreleri
ve iki kullanıcının geçmişi (19,84 sn). PC parola alanı için yerel
QEMU klavyesi kullanıldı. Diğer tuşlar seri. Kabuk259 artık ARM'da
25/25 ve PC'de 26/26, 16,03 sn. PC'ye özgü baslat yönlendirme tanısı
korundu. Geçici ARM çekirdeğinde geçmiş sıfırlamayı kaldırınca ikinci
kullanıcı '1 echo ada262' gördü, denetim rc=1. Seçici test_tumu.

## 6. Kapı · 22.46

calistir_seri262, ortak KEMGU testi CHATGPT_DOGRULA OK, dört
ardışık açılış, 121/121 × 2, 18,82 sn. Aynı kapıda beş komut
yalnız ARM64'te değişince 116/121 ve 121/121, make rc=2.
Kaynak geri alındı. Seçici test_tumu. Kılavuz dosyası değişmedi,
mevcut belge kayıtları yinelenmedi.

## Ek tur 2 · 22.48

Çift harita deseni ilk kayıtta reddedildi. Aynı ARM şemsiyesine
zaten bağlı iki yolu çıkardım. Kaydedilen harita 1356 canlı satır,
kapi178 10 sınama ve 4 bozma geçti. İki mimarinin toplam yankı
baytında ilk üç deney geniş satır, başa dön ve dar kes. İkinci
turda sarmadan sil, dar kesin önüne geçti.
İmleç hareketini metni yeniden yazmadan ilettim. 121/121 × 2,
17,01 sn. Geniş satır 33197 → 1142 ve 61857 → 30237 bayt.
Sarmadan sil bu turda değişmedi.

## Ek tur 3 · 22.50

Tek satırlık PC onayını koruyarak sarmadan sonra ekleme ve tek
hücreli geri silmeyi kısalttım. calistir_seri262 121/121 × 2,
17,52 sn. ARM'da sarmadan sil 2995 → 554. PC geniş satır,
başa dön ve sarmadan sil 7309, 6907 ve 4103 bayt.

## Sınır deneyi · 22.52

b32ac317d'de 1025 kod noktası girildiğinde iki kabuk da 1019 adet
z yazdı ve kesik komutu geçmişe ekledi. İkinci sorgu 1027 bayt.
Düzeltmeyle 1024 sınırı, tek fazla kod, geçmişe girmeme ve Ctrl+U
geçti. calistir_kem_os_arm beş açılış, calistir_seri262 125/125 × 2,
26,05 sn. İlk turun sıralaması bütün satırlar toplanarak düzeltildi.
Geçici KEMGU modüllerinde ortak öneki kısaltma, kapasite korumasını
etkisizleştirme ve 15 sütunu kabul etme sırasıyla 3, 5 ve 8 ile
reddedildi. Üç derleme de başarılı.

## Teslim denetimleri · 22.53

CRLF, ardından tek komut, üç baytlı silme ve taşma durumu eklendi.
calistir_seri262 129/129 × 2, 10 hücre ve imleç denetimi × 2,
iki ayrı oturum × 2, ortak konak testi, kapı içi 22,25 sn. Kabuk259
her mimaride 40/40, betik 8/8, arama 15/15, DNS A ve NXDOMAIN,
ARM 25/25 ve PC 26/26 tuş. Süre 15,03 sn.
[Ölçümler ve bulgular](../../docs/drivers/codex262_bulgular.md).

## Önceki kapılarla uyum · 23.02

İlk tahliye denemeleri ARM 77 sn ve PC 157 sn, köprü 323 test 68 sn,
kapsam ve taşınabilirlik geçti. Geçmiş adlarını ortak işlevde aramak
kılavuz, belge bağları ve üretilenler denetimini kırdı. Sabotaj158
eski ortak önek ve kapasite bozma noktalarını bulamadı. Beş komut
rc=2. Komut adlarını kabuk dağıtıcılarında tanıyıp geçmiş işlemini
ortak bıraktım. PC girişinde sınır ve çoklu eşte yazılacak uzunluk
yeniden doğrudan seçiliyor. Eşleme ve yazma tek modülde.
Kılavuz kaynağı, belge bağları ve 1172 sabotaj kaydı geçti, 443 kayıt
statik çözümleme dışında. Yeniden derleme ve beş ARM açılışıyla 77 sn,
seri262 129/129 × 2, 22,74 sn.

## Çoklu eş · 23.04

430c30639 ile iki seri uçta da ilk aday komuta bitişti.
C262-004'ün sınaması bu sürümde rc=2. Listeyi yeni satıra alınca
calistir_seri262 130/130 ve 11 hücre denetimi her iki tarafta geçti.
19,67 sn, calistir_kem_os_arm ile toplam 65 sn. build altındaki PC
kopyasında Dalga 14 ortak öneğine bir harf ekleme ve 25 kapasite
bozmaları birlikte derlendi. İlk denetim sütun 15'te fazla e buldu,
rc=1. Bu koşum kapasiteye ulaşmadan durdu.

## Konak örneklerinin üretimi · 23.09

Kök grafiği özyinelemeli alt make'i izleyemediği için üretilenler
denetimi ortak_test.kem dosyasına tüketici bulamadı, rc=2.
Dalga 223 gibi .kem.in şablonuna geçtim. Bir, iki ve üç kod noktalı
Türkçe ortak önekleri, imleçleri ve sınırları Python hesaplıyor.
Üretilen kaynağı dogrula.sh geçirdi. Üç ayrı modül bozması aynı
kaynakla 3, 5 ve 8 döndürdü. Şablon ve üreteç seri262 önkoşulu,
aynı 60 saniyelik sürede çalışıyor.

## Kapanış · 23.12 TSİ

Son üretim kodu ebca1e9bc, konak şablonu c69334ddd. Aşağıdaki son
koşumların tümü rc=0. Süreler duvar saati, hız kıyası yapılmadı.
VARSAYIM — Genişlik bildirmeyen seri uç 80 sütun. Ortak sınır
1024 kod noktası. 60 sn hazırlıktan sonra dört QEMU ve konak
testine ortak. Hazır ARM imajını kullanan tekrarlar D84_ARM_HAZIR=1
ile yapıldı. İlk derleme ve beş açılış bu değişken verilmeden koştu.

| Kapı | Süre (sn) | Gözlem |
|---|---:|---|
| calistir_kem_os_arm | seri262 ile 65 | Beş açılışta KEMGU KEM-OS OK. Her birinde RAM ≤ 1 GiB nedeniyle yalnız üst bellek alt sınaması atlandı |
| calistir_seri262 | 24 | İç ölçüm 22,82 sn. Konak ve 130/130 × 2, 11 hücre ve imleç × 2, iki hesap × 2 |
| calistir_kabuk259 | 14 | İç ölçüm 13,09 sn, 40/40, betik 8/8, arama 15/15, DNS, ARM 25/25 ve PC 26/26 tuş |
| calistir_arm_yanki109 | 23 | Ek deneme, dört vCPU ve iki iş varken AP beklemesinde 65 tuştan 40 yankı, bu yol kapalıyken 0 |
| calistir_arm_kabuk_tahliye | 90 | 120 × 10 komut, 22 tahliye, ikinci yarı +0 bayt. Tahliyesiz karşı koşumda beklenen panik |
| calistir_bm_x86_kabuk_tahliye | 153 | 150 tur, 4 tahliye, 44.769 boş çerçeve, süreç +0, kabuk 2.197.696 → 2.197.696 bayt |
| calistir_kilavuz137 | 36 | 14 sayfa, 178 komut ve QEMU oturumu |
| calistir_chatgpt_kopru | 70 | Kart ve 323 test |
| calistir_kapi_kayit | 3 | 1070 kapı, 94 gerekçeli istisna |
| calistir_kapi178 | 4 | 10 sınama ve 4 bozma |
| calistir_kapi_kapsam | 1 | 631 çağrı kalıbı ve giriş |
| calistir_sabotaj158 | 2 | 1172 kayıt, 443 statik olarak çözülemedi, 0 hata. Geniş takım kaydı yok uyarısı |
| calistir_uretilenler | 6 | 65 dosya güncel |
| calistir_belge_baglari | 1 | 163 belge |
| calistir_tarif_tasinabilir | <1 | 233 dosya |
| lint | 11 | Uyarı yok |

Üst bellek dışında yukarıdaki kapılarda atlama yok. Tek başına
PC kapasitesini 256'ya indiren geçici çekirdek 1024 kod noktasında
satır sınırı hatası verdi. Denetim rc=1 ile reddetti.

Şablon sonrası üretilenler ilk denetimde iki eski haritayı bildirdi.
Tüm kaynak ve harita parçası commit'lerinden sonra yalnız bir kez
`make -j1 uretilenler_yenile` çalıştı. Sürücü tablosu ve yüzey
haritası ayrı son commit'te. Diğer üretilenler değişmedi.
`python3 -B tools/kapi/kapi_secici.py --taban 520de9d51` yenileme
öncesi test_tumu, sonrası 203 hedef seçti. Paralel çalışma eki
gereği test_secili sadece önizlendi. Tam, geniş ve dayanıklılık
takımları koşturulmadı. Kapsam kontrolü 7f2e60023 sonrasındaki
21 dosyayı kabul etti. Görev dosyası değişmedi.
