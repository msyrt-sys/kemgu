# Dalga 127 · İlk masaüstü oturumu

Taban f6a99864, görev 8616f725. Tam takım entegrasyona bırakıldı.
Başlangıçta kemgu-te113w etkindi. Hazırlık sırasındaki ihlal aşağıda kayıtlı.
Görevde ayrı KAPSAM satırı veya ek havuz bulunmadığından H6/H8 maddeleri
ve DOKUNMA listesi esas alındı.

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

## C6 · Ölçülen 54 tur

`make -j1 D84_ARM_HAZIR=1 calistir_gunluk_omur127` 70 dk 56 sn
sonunda **kırmızı**. İlk ısınma turundan sonra 3624,67 sn konuk
süresi. Toplam 1620 iş, 45881 olay, 11718 ekran/seri/FAT kontrolü.
Sıra her tur için tohumdan yeniden hesaplanıp karşılaştırıldı.
Çökme ve çerçeve kaybı gözlenmedi. İlk ve son 13 turun ortanca
çizim sayaçları 15934813 ve 24146705. Artış %51,53, sınır %25.
C127-018 açık. Bütçe denetimi çıkıştan önce durduğu için bu koşumda
oturum kapandıktan sonraki çerçeve ve FAT kontrolüne gelinmedi.

| Tur | Geçen konuk tıkı | Boş çerçeve | Büyüme | Çizim medyanı (TSC) |
|---:|---:|---:|---:|---:|
| 1 | 0 | 39706 | 0 | 15756057.0 |
| 2 | 7716 | 39706 | 0 | 20061192.0 |
| 3 | 12348 | 39706 | 0 | 15934813.0 |
| 4 | 16787 | 39706 | 0 | 14166986.5 |
| 5 | 22538 | 39706 | 0 | 15628891 |
| 6 | 30818 | 39706 | 0 | 18099487.0 |
| 7 | 36304 | 39706 | 0 | 12707700.0 |
| 8 | 41329 | 39706 | 0 | 18388412.0 |
| 9 | 46681 | 39706 | 0 | 17497099.0 |
| 10 | 52500 | 39706 | 0 | 15436304.5 |
| 11 | 57373 | 39706 | 0 | 14136832.0 |
| 12 | 62952 | 39706 | 0 | 16987033 |
| 13 | 67639 | 39706 | 0 | 18604963 |
| 14 | 72457 | 39706 | 0 | 17098403.0 |
| 15 | 80091 | 39706 | 0 | 20336250 |
| 16 | 84873 | 39706 | 0 | 16549228 |
| 17 | 90114 | 39706 | 0 | 17959995 |
| 18 | 95808 | 39706 | 0 | 16072610.0 |
| 19 | 103719 | 39706 | 0 | 19894293 |
| 20 | 111461 | 39706 | 0 | 19892725.5 |
| 21 | 120227 | 39706 | 0 | 21449052 |
| 22 | 128123 | 39706 | 0 | 18624539.5 |
| 23 | 135642 | 39706 | 0 | 18674319 |
| 24 | 142352 | 39706 | 0 | 15935855 |
| 25 | 149151 | 39706 | 0 | 16574419.0 |
| 26 | 156018 | 39706 | 0 | 15657929.5 |
| 27 | 163984 | 39706 | 0 | 22470411 |
| 28 | 173042 | 39706 | 0 | 23958429.0 |
| 29 | 181168 | 39706 | 0 | 19556748.5 |
| 30 | 189989 | 39706 | 0 | 19539954 |
| 31 | 198025 | 39706 | 0 | 20437797.5 |
| 32 | 203597 | 39706 | 0 | 16704553.5 |
| 33 | 208642 | 39706 | 0 | 18441155.5 |
| 34 | 214086 | 39706 | 0 | 16141463.5 |
| 35 | 218676 | 39706 | 0 | 14384108 |
| 36 | 224397 | 39706 | 0 | 20166562 |
| 37 | 231965 | 39706 | 0 | 18602199.0 |
| 38 | 237952 | 39706 | 0 | 15480356.5 |
| 39 | 242693 | 39706 | 0 | 15805132 |
| 40 | 247261 | 39706 | 0 | 14628057.5 |
| 41 | 253666 | 39706 | 0 | 16633565 |
| 42 | 260254 | 39706 | 0 | 15511734 |
| 43 | 265627 | 39706 | 0 | 11896556 |
| 44 | 271259 | 39706 | 0 | 13970508.5 |
| 45 | 277107 | 39706 | 0 | 14647801 |
| 46 | 284157 | 39706 | 0 | 16990531.0 |
| 47 | 292190 | 39706 | 0 | 21938704 |
| 48 | 301849 | 39706 | 0 | 27386086 |
| 49 | 310979 | 39706 | 0 | 28317895.0 |
| 50 | 321428 | 39706 | 0 | 27225215 |
| 51 | 333690 | 39706 | 0 | 38351032 |
| 52 | 343773 | 39706 | 0 | 29170655.5 |
| 53 | 352533 | 39706 | 0 | 24146705 |
| 54 | 362467 | 39706 | 0 | 24817550 |

## D8 · Teslim denetimi

- `calistir_gunluk_konak127` son koşumda 4,25 sn. 56 koşul,
  16 onarım bozması, bir ölçek bozması, sekiz ölçüm bozması ve iki
  yerleşik yardım biçimindeki 30 iş doğrulandı.
- [Envanter](codex127_envanter.tsv) 964 aday satır içeriyor. Bunların
  93'ü eylem, 162'si tuş, 87'si fare koşulu ve 622'si metin. 833 satırda
  doğrudan kapı eşlemesi, 674 satırda birebir belge eşlemesi bulunamadı.
  Bunlar bağımsız işlev sayıları değildir. Statik tarama bütün dinamik
  ileti ve çağrı yollarını kanıtlamaz.
- `make -j1 D84_ARM_HAZIR=1 calistir_gunluk_masa127` ilk birlikte
  koşumda 461,67 sn, son yardım metniyle 263,31 sn. ARM64 KVM ve
  x86_64 TCG ayrı ayrı 30 iş, 806 M127 olayı ve 216 adım. Oturum
  kapatıldığında boş çerçeveler başlangıç değerine döndü. FAT
  bilgisi ve iki imajın kullanıcı belgeleri karşılaştırıldı.
  21 ve 25 için hatalar yalnız deney ELF'inde canlandırıldı.
- `calistir_masa_eslik117` ARM ve x86, `calistir_masa_kabul120`
  1 ve 6 sanal işlemci ile geçti. Son süreler sırasıyla 90,15 sn,
  82,33 sn ve 121,87 sn. Kabul deneyi yerel QEMU'nun
  kısıtlı sanal ağı ve build/ içindeki dosyalarla çalıştı.
- `_dalga42-pano _dalga42-surukle` 45,01 sn, `_dalga43-baski`
  116,88 sn. Üçü de geçti. Bu hedefler için
  `make -j1 -f Makefile -f tests/drivers/Makefile.drivers KEMGU_ELF_ONBELLEK=1`
  kullanıldı.
- `calistir_chatgpt_kopru` kart ve 322 test, 255,45 sn.
  `calistir_kapi_kayit` 935 kapı, `calistir_kapi_kapsam` 631 çağrı,
  `calistir_belge_baglari` 136 belge, `calistir_uretilenler` 65 dosya,
  `lint` uyarısız. Hedeflerde atlama yok.
- Belge bağları yinelenen Super+Ok satırını yakaladı. Tekrar kaldırılıp
  yerleşik dizin de yenilendi. `calistir_kilavuz` 35 komutu eşledi,
  ilk güncel koşumda 246,5 sn ile 180 sn sınırını aştı.
  `make -j1 KEMGU_ELF_ONBELLEK=1 calistir_kilavuz` aynı 35 komutla
  ve önbellek isabetiyle 127,6 sn sürdü, geçti.
- `python3 -B tools/kapi/kapi_secici.py --taban f6a99864` son durumda
  tests/qemu/dalga43_surec.py için eşleme bulamadığından tam takım
  seçiyor. Paralel koşum eki gereği `test_secili` üzerinden tam takım
  başlatılmadı. İlgili basınç senaryosu ayrıca çalıştırıldı.
  Tam takımlar entegrasyona bırakıldı.
