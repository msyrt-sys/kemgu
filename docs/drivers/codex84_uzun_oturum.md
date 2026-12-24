# H6 · Tek masaüstünde 60 dakika

24 Aralık 2026, yerel x86_64 QEMU TCG, 1024 × 768 GOP, imzalı PXE
RAM diski. `make calistir_x86_masaustu_temel SURE_DK=60` rc 0.
Kabuğun ve ilk karenin hazırlanmasından sonra 3.600,648 saniye
boyunca aynı PID 1 ile 1.309 tam tur. Derleme, açılış ve kapanışla
toplam 3.646,16 sn. Süre verilmezse üç tur, ölçülen 59,36 sn.
`SURE_DK=480` sekiz saatlik biçimi seçer. Fiziksel koşum yapılmadı.

## Ölçüm eğrisi

Her satırdaki aralık o beş dakikada biten **bütün** turların en küçük
ve en büyük değerlerini gösterir. Son satır son turun 648 ms taşmasını
da içerir. Sayılar bayt, çerçeve ve dosya adedidir. Tek sayı sabit kaldı.

| Dakika | Tur | Canlı çekirdek | Canlı kullanıcı | Kullanıcı heap üst sınırı | Boş çerçeve | Açık dosya |
|---|---|---|---|---|---|---|
| 0–5 | 1–91 | 8229152–9081904 | 1933776 | 2284064–2349648 | 90425 | 0 |
| 5–10 | 92–201 | 8229152–9081904 | 1933776 | 2349648 | 90425 | 0 |
| 10–15 | 202–316 | 8360352–9081904 | 1933776 | 2349648 | 90425 | 0 |
| 15–20 | 317–425 | 8360352–9081904 | 1933776 | 2349648 | 90425 | 0 |
| 20–25 | 426–536 | 8360352–9081904 | 1933776 | 2349648 | 90425 | 0 |
| 25–30 | 537–644 | 8294768–9081904 | 1933776 | 2349648 | 90425 | 0 |
| 30–35 | 645–757 | 8294736–9081904 | 1933776 | 2349648 | 90425 | 0 |
| 35–40 | 758–869 | 8294768–9081904 | 1933776 | 2349648 | 90425 | 0 |
| 40–45 | 870–977 | 8294768–9081904 | 1933776 | 2349648 | 90425 | 0 |
| 45–50 | 978–1084 | 8229152–9081904 | 1933776 | 2349648 | 90425 | 0 |
| 50–55 | 1085–1197 | 8294768–9081904 | 1933776 | 2349648 | 90425 | 0 |
| 55–60 | 1198–1309 | 8360352–9081904 | 1933776 | 2349648 | 90425 | 0 |

- Çekirdek heap üst sınırı 15.531.568 bayt, kalıcı bölge 5.044.480
  bayt. Canlı çekirdek 8229152–9081904. Kabuk komutlarının geçici bölgesi
  7112–526360 arasında dolup boşaldı. Çekirdek kalıcı bölgesi hiç büyümedi.
- Kullanıcı üst sınırı ilk turda 2.284.064, ikinci turda 2.349.648
  bayt. Sonraki 1.307 tur aynı kaldı. Kalıcı bölge 358.696 bayt.
  İki üst sınır da `kem_bump - __heap_start` ile hesaplandı. Canlı
  miktardan serbest listedeki bloklar çıkarıldı. Örnekler olay bekleme
  evresinde ve QMP duraklatılmışken alındı.
- Her turda `sistem durum` bir süreç, sıfır açık dosya ve sıfır soket
  bildirdi. Fiziksel bit haritası boş sayfa sayısını doğruladı.
  94.019 → 90.425 → 94.019. Kapanışta başlangıçtaki bit haritası
  birebir geri geldi, kullanıcı heap sıfıra döndü.
- 26.180 SHA-256 ve bayt karşılaştırması geçti. Saat çubuğu dışındaki
  1024 × 744 piksellik gövdenin her turdaki karması
  `e3d55c52d72120c7e8eab0b1f73b43ed4ce1d8c7bc83256a4d0aabbbae4fdae3`. Tam karede saat de var.
  1309 farklı tam kare kaydedildi.
  İlk karma `ebbad201aebd251ee221ab9d8963b5ee3304562a4b53aea97a31798867696e32`, son karma `b932fab71b1c4f09947ec4d4270bfa909ab3f5231c829a0a4efc57c3f4012116`.
- Oturum boyunca panik ve yasak satır sayısı sıfır. Elle açılan imajın
  başlangıcında otomatik açılışın kapalı olması ayrıca doğrulanıyor.
  Bu bildirimin tekrarı da hata.

## Her turda yapılanlar

Başlangıç terminalinde yazıp silme, Dosyalar'da fareyle resme çift
tıklama, Görüntüleyici'de PNG piksellerini sınama, Düzenle'de yazıp
silme ve kaydetmeden çıkma, Ayarlar'da 1× → 2× → 1×, Görev
Yöneticisi'nde 60 sn → 10 dk → 60 sn, yeni terminal açıp yazma.
Her uygulama kapatılıyor. İlk terminal karşılaştırma için açık kalıyor.

## Ön denemeler

Düzeltmesiz sürüm ikinci turda kullanıcı heap ve kalıcı bölge
özdeşliğini bozdu. 22 turda kalıcı bölge 381.400 → 872.872 bayta
yükseldi. Dosya yolunun, grafik geçmişinin ve çizim metninin ömrü
sınırlandı. Ayrıntılar [ilerleme notunda](codex84_ilerleme.md).

Ayarları ham adresle ileten ara sürümün paralel deneyinde 1.099 tur
sonra Görüntüleyici başlığı farklı geldi. Son başarılı örnek
3.020,145 sn. Konuk iki tıklama arasında en çok 40 tik kabul ediyor.
Olaylar arasındaki tik farkı kaydedilmediği için sebep kesinleşmedi.
Son sürümün 1.309 turluk ölçümü ayrı bir açılışa ait.
