# Dalga 127 · İlk masaüstü oturumu

Taban f6a99864, görev 8616f725. Tam takım entegrasyona bırakıldı.
Başlangıçta kemgu-te113w etkin olduğu için QEMU çalıştırılmadı.

## A1 · Envanter

`python3 -B tools/codex/envanter127.py > build/envanter127.tsv` güncel kaynak konumlarını
ve kılavuz satırlarını çıkarır. “sınanmadı” doğrudan gözlem saptanmadığını,
“belgelenmedi” metnin birebir bulunmadığını gösterir. Özellikle birleşik
kısayollar ve dinamik iletiler için sonuç ihtiyatlıdır. Fare dalları kaynak
koşuluyla, tanınmayan tuşlar ham koduyla görünür. Metin taraması sabit
etiketleri ve ileti parçalarını da içerir. Kapı adı deneyin adresidir,
o koşumun geçtiği anlamına gelmez.

## A2 · İşler

Kılavuzda 01–30, son on iş hata/iptal. İlk tarama 963 aday satır.
Seçici f6a99864 üzerinde artık tam takım seçmiyor. A sonundaki
`test_secili` QEMU'lu belge15 istediğinden etkin servis bitene ertelendi.

**Koşum kuralı ihlali** · ARM hazırlığında 18.19 civarında servis etkin iken
yanlışlıkla çağrılan calistir_kem_os_arm derlemenin ardından beş QEMU
deneyi çalıştırdı (build/hazir127.log, 57,6 sn toplam). Bunlar kabul
ölçümüne sayılmadı. Sonraki komutlarda yerel PATH koruması eklendi.

## B3 · Konak

`make -j2 calistir_gunluk_konak127` 2,57 sn, 56 koşul. Python'un
UTF-8 bayt konumları, sözcük aralıkları, posixpath ve merkez ölçek
hesabı karşılaştırıldı. İlk pikselde 1× yerine 2× sabotajı derlendi ve
çalıştırmada 10 ile reddedildi. İmzasız bayt karşılaştırması için iki
taraf da 0–255 aralığına alındı.

## B5 · İlk kullanım

İki ELF de bağlandı. Kayıt yolunun korunması, yeni dosyada çakışma,
farklı kaydetme, boş ad, salt okunur hedef, boş arama, yanlış değiştirme
seçimi, arka plandaki kirli belge ve dolu disk için geçici kopyada on ayrı
bozma beklenen 1–10 kodlarını verdi. Konak kapısı 2,63 sn. Köprü 322
test ve kart, 254,05 sn, atlama 0. Ekran kontrolleri B4'e bağlı.

## B4 · QEMU hazırlığı

Seri M127 ölçüm işaretini yalnız deneme ELF'ine ekledim. İki mimarinin
masaüstü ve yaz.elf ikilileri bağlandı. İki geçici GPT imajında EFI ve
FAT kontrolleri geçti. İlk x86 hazırlığında altı bm_x86 nesnesi eksikti.
Make önkoşullarını derleyip yeniden sınadım.

19.52'de servis inactive oldu. B4'ün 90 dakika ara kaydı (19.57):
ARM64'te 01–17 ve 18–30 iki ayrı koşumda geçti. 18'de F2 ilk simgeyi
seçili gösterdiği için PSF beklentisi düzeltildi. C127-016 nedeniyle
ARM'da çizim profili kapalı. İki mimarinin birlikte koşumu D8'de,
çizim ölçümü için x86_64 denemesi C6'da.

x86_64 ilk turu 30 iş, 793 olay, 95,74 sn. İlk karışık turda
16→12 geçişinde Kapat seçildi. Fare seçiminin klavye satırını
değiştirmediğini doğrulayıp betiği düzelttim. Menüdeki Kapat için de
veri kaybını önleyen onayı ekledim. Bu değişiklikten önceki tek tam
karışık turu süreye katmadım. 20.02'de yeni ikiliyle baştan başladım.
Konak, kayıt ve kapsam 6,31 sn, 16 onarım sabotajı.

## C · Bir saatlik oturum

`make -j1 calistir_gunluk_omur127` yalnız dayanıklılık sınıfında.
x86_64 üzerinde aynı masaüstünde her turda 30 işin tamamı tohum 127 ile
karıştırılır. İlk turdan sonra en az 360000 konuk tıkı (10 ms)
beklenir. `build/oturum127-*.tsv` her turda yazılır. İlk turdan
sonra en fazla 64 sayfa büyüme ve ilk/son çeyrek çizim medyanında
en fazla %25 artış eşiklerini bu deney için seçtim. Ölçü birimi
TSC tıkı, bellek ölçüsü fiziksel ayırıcının boş çerçeve sayısı. Eksik süre,
bellek artışı ve yavaşlama yapay örnekleri reddedildi. Kılavuz ve
seri sıra bozma örnekleriyle toplam sekiz olumsuz deneme.

İkinci denemede 4 tam turdan sonra 10. işin eski “Dosya hazır” satırı
erken eşleşti. FAT henüz yazılmadığı için dosya denetimi bunu yakaladı.
Terminal dolduğunda artık son çıktı ve ardından komut istemi aranıyor.
20.09'da 127 tohumuyla süre baştan alındı. İlk yedi turda her seferinde
39706 boş çerçeve ölçüldü.

## D · Yardım ve teslim kapıları

Kılavuzun iki yerleşik biçiminde de bellekte üretilen 30 adımı
doğruladım. Konak kapısı 3,99 sn, 56 koşul, 15 onarım bozması, bir
ölçek bozması ve sekiz ölçüm bozması. Kayıt 935 kapı, kapsam, belge
bağları ve kullanıcı metin bağlantısı geçti. Ön denetim altı bayat
türev bildirdi. Yenileme son ayrı commit'e bırakıldı.

Yerleşik iki yardım metnindeki her adımı boşlukları eşleyerek sınayan
konak deneyi önce 05'te kaldı. Masaüstü metninde uzun Türkçe dosya adı
tireden bölünüyordu. Alıştırmalarda bu bölmeyi kapatınca 30/30 geçti
(konak ve lint127 toplam 1,87 sn). QEMU hatalarında son PPM ve seri
kaydın sonu tanı için saklanıyor.
