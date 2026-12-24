# Dalga 84 bulguları

## C84-001 · Boş iç diske kurulum ile yazma izni çakışıyor

QEMU, sıfırlanmış NVMe imajı, kurucu USB. `dalga41-kur` içinde
`kur nvme0 --evet` için kâhin `KUR TAMAM` bekliyor. Konuk ilk yazıda
`BOLUM RET nvme0 lba=34 adet=1` ve `ic disk salt okunur` döndürüyor.
İki diskli QEMU'da onaysız çağrı için uyarı ve iki disk özeti doğrulandı.
Onaydan sonra AHCI için de aynı LBA reddedildi. Dalga 80'de gelen
`bd_aralik_acik` yalnız doğrulanmış KEMGU bölümüne izin veriyor.
Kurucunun ilk işareti henüz böyle bir bölüm bulunmadan yazılmak isteniyor.

Bu bir ürün sözleşmesi çakışması. Kurucuyu sınayan kâhinlerde olumlu
kurulum beklentisi duruyor. Sırf kurulum geçsin diye GPT, ESP veya boş
disk için yazma yetkisi açmadım. Kapsamındaki kurulum senaryoları
`dalga41-kur`, `dalga41-ag-kur`, `dalga41-sifreli-kur`,
`dalga41-kur-saglamlik`, `dalga41-yayinci-esp`, `dalga41-ek-kapilari`,
`dalga44-cift-disk`, `dalga46-kur-onay` ve `dalga54-m2`.
Kurulumun yalnız hazırlık olduğu deneyleri ayrı sanal imajlarla koştum.

## C84-002 · ESP tanısı açılış süresi sınırını aşıyor

`dalga46-acilis-olcum` yedi çiftte eş EFI ve çekirdekle dönüşümlü
açılış yapıyor. Sınır hem tanı hem son günlük yazısı için %5.
Eş çift ölçümünde %10,224, %5,434 ve %12,106 tanı etkisi gördüm.
Son koşuda medyan EFI devrinden kabuğa 602,811 → 1.174,499 ms,
son günlük yazısı 1,816 → 64,430 ms. Son yazının etkisi %1,265.
Yalnız son yazıyı ölçmek aşımı saklardı. Zaman sınırını ve ara
aşamalardaki kalıcı kayıtları korudum.

## C84-003 · Donuk kaynak özeti güncel değil

`make calistir_altin_sonuc` ilk olarak
`test/ornekler/kem_os_x86_kabuk.kem silindi veya değişti, tazele`
bildiriyor. Bölüm A'da eklenen ext2 izin denetimi kaynak baytlarını
değiştirdi. `python3 -B -X utf8 tools/altin/sonuc.py --derleyici build/codegen --yenile --isci 2`
ile yazmadan karşılaştırdım. 2.558 satırda tek fark 2520. satırdaki
kaynak karması (`e28c4799067a…` → `aea1fadb6ab9…`). Beklenen ve
ölçülen kip `ret`, çıkış 1. Derleyici çıktısı farkı yok. Donuk tabloyu
güncellemek bu dalganın kapsamı dışında. İzin denetimini korudum.
#535 ile birleşimden sonra aynı yazmasız karşılaştırma 2.709 satırda
aynı tek farkı bu kez 2671. satırda verdi. `test/altin` değişmedi.

## C84-004 · ARM VirtIO TX tamamlanması konak zamanlamasına duyarlı

`dalga39-psk-qemu` tekil koşuda geçtiği halde ARM KVM ile yük altında
20 açılıştan ikisi başarısız oldu. Bir kayıtta 49156 → 443 için SYN,
SYN-ACK ve ACK 123 µs içinde gözlendi. Konuk TCP bağlantısı kurulamadı
dedi. Yalnız derleme dizinindeki tanı imajında `arm_ag_gonder` içinde
`vnet_gonder` hata dönüşüne seri işaret ekledim. 40 açılışta üç TCP ve
bir DNS hatasının dördünde de işaret çıktı. Tek hata dönüşü TX used
sayacı değişmeden 100.000.000 yoklamanın tükenmesi.

QEMU'da ioeventfd kapalı deneme de 4/30 kez başarısız oldu. KVM vCPU
ve QEMU G/Ç iş parçacığı aynı çekirdekte çalışırken aynı ürün imajı
30/30, ardından çekirdeği işlem kimliğine göre seçen son kâhinle 30/30
geçti. PSK ve sabotajı aynı zamanlamayı kullanıyor. İstek yinelemesi
yok. Ürün tarafındaki `runtime/kem_virtio_net.kem` görev kapsamı dışında.
Farklı zamanlamada aynı sabit yoklama sayısı hâlâ tükenebilir.

## Tarihsel ölçümler

Dalga 43 ve 44 envanterleri ilk deneyde eski yol listeleri nedeniyle
kırmızıydı. Görev 84 için geçerli listeyle ikisi de geçti. Başka
dallarda özgün kapsam denetimleri korunuyor.
`dalga44-takim-kaydi` iki eski koşumun günlüklerini ve çıkış kodlarını
bekliyor. İlk eksik girdi `build/dalga44/son1.rc`. Bu veriler olmadan
sonuç ölçülemez. Eski takım kaydı yerine yeni sonuç koymadım.

## Derleyici

Ölçüm kodu ile asıl modülün aynı tipleri iki kez içeri alması ve bir
modülün özel alanına başvurulması kâhin hatasıydı. Derleyici kaynakları
değişmedi.

## Birleşik çalıştırma

- `calistir_dalga35_arm_omur` ilk toplu koşuda açma, yazma ve kapatma için
  tek hata kodu olan 21'i verdi. Bu üç dönüşü ayırdım. Ayrı derlenmiş aynı
  deneyin on açılışında eski örnekleyici üç kez 4.374,4 bayt/tur bildirdi.
  İki örnek arasında 131.232 bayt fark vardı. Durum 3'te BSP'nin geçici
  alanı canlı olabiliyor. Durum 1 veya 2'de alınan beş bağımsız ölçümde
  1.267.104 → 1.267.104 bayt görüldü. Özgün G/Ç hatasının hangi işlemden
  geldiği tekrarlanamadı. Yeni tanı açmada 2100, yazmada 3100, kapatmada
  4100 tabanından dönüş değerini çıkarıyor.
- `dalga39-https-olcum` birleşik koşuda ARM konuğunun TCP bağlantısını
  kuramadı. Tekrarında her iki mimaride iki kipin 8 MiB verisi geçti.
  Bağlantı hatasının nedeni açık. Başarısız denemeyi gizleyen otomatik
  tekrar yok.
- Dalga 83'te eski takımın bağımsız CPU ölçümü yok
  ([süre kaydı](codex83_sure.md)). 9.914,42 CPU saniyesi yeni takımın
  tamamına ait. Kaldırılan PXE turundan belirlenen 88,12 CPU sn
  tavanı ve değişen kapıların maliyetleri [B4 hesabında](codex84_ilerleme.md).
  Tam takıma yeni bir kapı eklenmedi.

## Yük deneyinde ayrılan nedenler

SMP bellek testi yüklü yedi koşumda 150 saniyeyi geçerken konuk
sahiplik kaydı üretmeye devam etti. Eksik izi başarı saymak gerçek
hataları saklıyordu. Yeni denetim tam izi ve geri verilen sayfaları
arıyor. G56'da konuk deneyi başlamadan geçen derleme zamanı olay
süresine karışıyordu. Masaüstünde son tuş ile boyamanın bittiği
durak ayrıldı. ARM ağ kaydında aynı portun iki uçta seçilebildiği
gözlendi. İki IP ve iki porttan yön çıkarmak aynı kayıttaki sahte
boşluğu giderdi. Eski panik37 ve G76 hataları deneyde tekrarlanmadı.
[Koşumlar](codex84_yuk.tsv) ve [sekiz mutasyon](codex84_ilerleme.md#mutasyonlar)
bu sonuçların sınırlarını gösteriyor.

## 1.0 sonrası

Arşiv kapıları için ilgili dal, taban ve iki özgün günlük birlikte
saklanabilir. Eski bir envanter o zaman kendi teslimi üzerinde tekrarlanabilir.

## Önerilen LOOP metni

- H5 kapsamında boş GPT alanına kurulum isteği ile iç diskin bölüm
  düzeyindeki koruma sözleşmesini birlikte ele al. Yetkisiz yazma
  reddini, diğer disk özetini ve onayı ayrı ayrı sına.
- ESP tanısı açıkken ilk isteme kadar sürenin bütçesini denetle.
  Aşama kayıtları, donanım raporu ve son günlük yazısını ayrı ölç.

- H6'da uzun oturumlarda çift tıklamaların konuk tiklerini de kaydet.
  Ara sürümde 1.100. turda Görüntüleyici başlığı beklenenden
  farklıydı. Son sürümde 1.309 turda tekrarlanmadı. [Eğri ve ölçüm
  koşulları](codex84_uzun_oturum.md).
