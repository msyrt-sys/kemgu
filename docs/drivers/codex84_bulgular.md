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

## Tarihsel ölçümler

Dalga 43 ve 44 envanterleri eski izinli yol listelerine göre bu dalın
değişikliklerini reddediyor. `dalga43-kapilari` aynı envanteri çağırıyor.
`dalga44-takim-kaydi` iki eski koşumun günlüklerini ve çıkış kodlarını
bekliyor. İlk eksik girdi `build/dalga44/son1.rc`. Bu veriler olmadan
sonuç ölçülemez. Eski takım kaydı yerine yeni sonuç koymadım.

## Derleyici

Ölçüm kodu ile asıl modülün aynı tipleri iki kez içeri alması ve bir
modülün özel alanına başvurulması kâhin hatasıydı. Derleyici kaynakları
değişmedi.

## 1.0 sonrası

Arşiv kapıları için ilgili dal, taban ve iki özgün günlük birlikte
saklanabilir. Eski bir envanter o zaman kendi teslimi üzerinde tekrarlanabilir.

## Önerilen LOOP metni

- H5 kapsamında boş GPT alanına kurulum isteği ile iç diskin bölüm
  düzeyindeki koruma sözleşmesini birlikte ele al. Yetkisiz yazma
  reddini, diğer disk özetini ve onayı ayrı ayrı sına.
- ESP tanısı açıkken ilk isteme kadar sürenin bütçesini denetle.
  Aşama kayıtları, donanım raporu ve son günlük yazısını ayrı ölç.
