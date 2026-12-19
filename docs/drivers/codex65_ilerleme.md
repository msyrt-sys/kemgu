# Dalga 65 ilerleme günlüğü

19 Aralık, 21.11, Spark aarch64. Başlangıç b3fc0206. Hedef x86_64 QEMU TCG.
Bölüm komutları için `make -f tests/drivers/Makefile.drivers` kullanıldı.
Her seçici önceki bölümün son commit'ini taban alır.

- **1** · dalga65-ses rc=0. C ve self-host, 44.100 ve 48.000 Hz, her birinde 24.001 stereo çerçeve birebir. Kısa RIFF reddedildi. Bit 14 temizlenince SDnFMT denetimi rc=1.
  Seçici 7 hedef, rc=0 · 21.17

- **2** · MSI ve MSI kapalı BCIS yoklaması iki derleyicide geçti. 14 IOC, LPIB ilerledi. Yoklamada olayı ikişer sayınca HDA_AKIS underrun donem kaybi, rc=1.
  Seçici 5 hedef, rc=0 · 21.21

- **3** · dalga65-ses ve hda_analog_test geçti. D0, DAC, pin ve biçim CORB üzerinden okundu. Pin çıkışı kapatılınca 0x70740 denetimi rc=1. EAPD ve karıştırıcı için fiziksel doğrulama gerekiyor.
  Seçici 5 hedef, rc=0 · 21.22

- **4** · ses cal, ton, dur, seviye ve rapor iki derleyicide geçti. 32 kHz reddi, sıfır düzeyinde sessizlik, seri komutla erken durma ve RUN denetlendi. Üst sınır 101 yapılınca rc=1.
  Seçici 5 hedef, rc=0 · 21.25

- **5** · İki derleyici ve QEMU ile geçici çekirdekte CORB bildirimini, RUN yazısını ve 64OK koşulunu ayrı sınadım. Üç tanıdan sonra aynı oturumda 19.200 çerçeve çaldı. 32 bit sınırını kaldırınca adres deneyi rc=1.
  Seçici 5 hedef, rc=0 · 21.27

- **6** · Seri soket, VGA kapalı. C ve self-host ile BS, DEL, Ctrl+C, Ctrl+U, CSI geçmiş ve taslak, sol/sağ ve Tab yankısı geçti. 21 yerine 23 ile satır silinmedi, rc=1.
  Seçici 7 hedef, rc=0 · 21.29

- **7** · 115200 varsayılan UART, 65.529 baytlık satır ve karışık LF/CRLF içeren 65.536 bayt dosya iki derleyicide birebir geçti. CRLF kapatılınca hazır satırı zaman aşımı, rc=1.
  Seçici 8 hedef, rc=0 · 21.32

- **8** · VGA ve klavye olmadan ses raporu 129 bayt, donanım raporu 6.957 bayt. İki derleyicide seri çıktı FAT ile aynı. Donanımdan HDA çağrısı silinince eksik rapor yakalandı, rc=1.
  Seçici 5 hedef, rc=0 · 21.34

- **9** · G6 için kılavuzdaki Python örneği 22.050 stereo çerçeve üretti. WAV başlığı ve iki IOC hesabı doğrulandı. Ton için 14 yerine 13 yazınca rc=1.
  Seçici 2 hedef, rc=0 · 21.36

- **10** · dalga65-sol rc=0. Sahte FIFO ve günlükte 6 test. Günlüğün başına dönünce eski hazır satırı kabul edildi, test_bayat_satir rc=1.
  Seçici 4 hedef, rc=0 · 21.38

## Ara tam takım 10

`make -k -j10 --output-sync=target test_tumu_olcum` · c3c308bc · rc=0.
265 ölçülen kapı, duvar 21 dk 01 sn, kapı toplamı 3 sa 28 dk 34 sn.
Yeni geçici dizin 0. Günlükte 18 büyük harfli ATLANDI, `grep -ic atlandı` ile 46 satır.
ARM ağ, x86 boru ve çekirdek önbelleği süre bütçelerini aştı. Bu üç uyarı kapı hatası üretmedi.
Takım sürerken T6 ve ek havuz denemeleri ayrı kaynak kopyasında yapıldı.

## Okuyucu ve teslim

- **11** · T6 CSS. C ve self-host ile konak ve QMP pikselleri geçti. Üç kutu, göreli ve mutlak konum, yarım glif, iç kutuda aşağı ve yukarı kaydırma. Sabit genişlik toplamını sıfırlayınca yerleşim testi rc=1.
  Seçici 5 hedef, rc=0 · 22.02

- **12** · T6 GET. İki derleyicide konak, QMP ve yerel sunucu geçti. Türkçe, boşluk, artı ve & kodlaması, edilgen seçenek ve göndermeyen düğme sınandı. Son seçili radyo düğmesinin önceliği kaldırılınca rc=1.
  Seçici 5 hedef, rc=0 · 22.04

- **13** · İki derleyicide Tab, Shift+Tab, iç kutuda bağlantı, form halkası ve yalnız klavyeyle GET piksel kapısı geçti. Eşit ve negatif sıralar ile kırpılan öğe konakta sınandı. Öncelik karşılaştırmasını ters çevirince rc=1. Dalga 61 alan kâhini yeni çerçeve dahil iki derleyicide geçti.
  Seçici 5 hedef, rc=0 · 22.07

- **14** · HDA ve Okuyucu belgeleri. CBL, ton çerçeveleri, IOC, GET kodlaması ve ekran bağlantıları doğrulandı. CBL 32767 olunca rc=1. T1–T5'in 58 konak testi geçti. Birleştirme ve teslim ölçümü ek havuzdan sonra.
  Seçici 3 hedef, rc=0 · 22.09

- **Ek 1** · HDMI ELD. Geçici QEMU çekirdeğinde adres 2 için beş sentetik pin ve adres 0 için gerçek HDA modeli iki derleyicide geçti. Bağlantısız, kısa temel bloklu, geçersiz baytlı ve denetim karakterli adlar atlandı. Geçerlilik biti yok sayılınca rc=1.
  Seçici 5 hedef, rc=0 · 22.11

- **Ek 2** · Kayıt. C ve self-host, hda-duplex ADC 4 ve pin 5, FAT WAV 9600 çerçeve fark 0. ADC yokken dosya oluşmadı. Geçici karma ağaçta ADC 2, karıştırıcı giriş 1 ve mikrofon 5 seçildi. ADC etiketi 2 yapılınca rc=1.
  Seçici 7 hedef, rc=0 · 22.13

## Teslim hazırlığı

`make -j4 -f tests/drivers/Makefile.drivers test-dalga65` · 338d8658 · rc=0.
İki derleyicide altı çıkış yakalaması, iki giriş kaydı, ADC'siz iki olumsuz
deney, iki seri oturum, altı T6 QEMU deneyi ve üç konak testi geçti.
Geçici çekirdekteki hata ve kodek denemeleri de geçti. Sahte FIFO için
altı birim testi geçti. `make -f tests/drivers/Makefile.drivers lint` rc=0.
