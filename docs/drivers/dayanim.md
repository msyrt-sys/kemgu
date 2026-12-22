# H5 dayanım deneyi

`make calistir_x86_dayanim_kisa` iki derleyiciyle ayrı 512 MiB TCG
konukları açar. Dalga 73'ün imzalı PXE yolu ve geçici FAT32 RAM diski
kullanılır. QEMU kullanıcı ağı kısıtlıdır. Dinleme portunu işletim
sistemi yalnız 127.0.0.1 üzerinde ayırır. Kâhin gerçek portu QMP'den
okur. Uzun örnek için `make calistir_x86_dayanim_uzun SURE=86400`
kullanın. Betiğin `--sure` parametresi birer saniyelik konuk örneği
sayısıdır. Konak yükü altında duvar saati daha uzun sürebilir.

1. Yardım, geçersiz aralık, boşta yayın, tek canlı süreç ve durdurma
   sınanır. QMP üzerinden tık, ayırıcı serbest listesi, canlı süreçler
   ve TCP sayıları okunur. Kullanıcı heap'i bir sürecin eşlenen heap
   penceresidir. İç parçalanmayı ve süreç içi sızıntıyı ölçmez.
2. `ag tcp dinle` çalışırken her bağlantıya ayrı sayaç gönderilir.
   İstemci tüm yankıyı ve ardından EOF'u ister. Bağlantılar arasında
   200 ms bekler. Kabuk aynı anda RAM diskinden bir ELF başlatır,
   tur etiketini ve çıkışını bekler, aynı etiketi dosyaya yazıp okur.
   Silmenin ardından okuma özellikle “bulunamadi” vermelidir.
3. En son bağlantı kapandıktan sonra konuktaki kapanış sayısı ile
   istemcinin doğruladığı toplam eşit, açık yuva ve canlı süreç sıfır
   olmalıdır. Son `echo yasiyor` yanıtı da zorunludur.

## Kabul sınırları

İlk %20 (aşağı yuvarlanır) yalnız bellek hesabından çıkarılır.
Zaman artmalı, düzgün kapanma sayısı gerilememeli ve ısınmadan sonra
artmalıdır. Tek bir TCP hatası bile tüm kaydı geçersiz kılar.

- Çekirdek tepe sınırı 32 MiB. İlk PXE ölçümünde 1,51 MB altında
  kalan canlı veri için geniş pay ve 512 MiB konuğun en çok 1/16'sı.
  Kullanıcı sınırı tek v3 sürecin heap penceresi olan 8 MiB.
- Gerçek milisaniyeler üzerinde en küçük kareler eğimi her iki
  heap için en çok 12 KiB/s. İlk 22 turda tahliye 7–8 tur arayla
  yaklaşık 448 KiB geri verdi. Bu dalgalanma kısa kaydın başı ve
  sonunda farklı fazda olabilir. Ham eğim ve tepe her bloğu sayar.
- Küçük sızıntılar için ikinci eğim sınırı 16 B/s. Çekirdek farkından
  en yakın tam bölge bloğu çıkarılır. 65.536 bayt kapasiteye 24 ve
  16 baytlık başlıklar eklenip 16'ya hizalanınca 65.584 bayt eder.
  Ardışık düzeltilmiş farklar toplanır. Kullanıcı verisi doğrudan
  ölçülür. 16 B/s bir hizalama birimidir. Saniyede bir 64 baytlık
  kayıp, başlıkla 80 B/s artış yapar. Bu denetim tam blok kaybını
  tek başına ayıramaz, bu yüzden ham eğim ve tepe de zorunludur.

## Mutasyonları yeniden üretme

Depo kökünde aşağıdaki iki komutu çalıştırın. İlk komut altı ayrı
çekirdek derler, bu yüzden kısa takımın dışındadır. Derleme hatası
veya ilgisiz bir çalışma hatası mutasyonun saptandığı anlamına gelmez.

```sh
python3 -B tools/kapi/konak.py x86_64 tests/qemu tools/codex -- tests/drivers/uart/dalga75_sabotaj.py
python3 -B tools/yuk/tekrar.py calistir_x86_dayanim_kisa --n 3 --sure 300
```

Her derlemede yalnız geçici kaynak değişir. Sızıntı her yazmada 64
bayt ayırır. İkinci mutasyon beşinci bağlantıyı yankı vermeden
kapatır. Üçüncüsü silme yapmadan başarı döndürür. Normal koşumda
üç tekrarın hepsi atlamasız geçmelidir.

## Kayıtlı SOL ve seri günlükleri

`python3 tools/g6/dayanim.py günlük` ham seri veya SOL JSONL alır.
JSONL'de yalnız alınan baytlar birleştirilir. Tek deney kaydı kullanın.
En az 20 tamamlanmış örnek, artan zaman, TCP ilerlemesi ve sıfır hata
gereklidir. Yarım satır, panik veya yeniden açılış reddedilir. Tek satır
özette eğimler B/s, tepeler bayt cinsindendir. Başarı kodu 0, ret 1.

`python3 tools/g6/dayanim_istemci.py --hedef ADRES --port PORT --sure SN`
ayrı bir test istemcisidir. Üç parametre de zorunludur. Sunucuda
`ag tcp dinle` ve `dayanim 1` başlatılır. İstemcinin doğruladığı sayıyı
son kapanış sayacından başlangıç değeri çıkarılarak bulunan farkla
karşılaştırın. Seri kayıt tek başına yankının içeriğini kanıtlamaz.
Fiziksel cihaz için 24 saatlik kabul kanıtı ayrıca toplanmalıdır.

## PXE açılışı

`python3 tools/g6/kapi_denetle.py günlük` tek açılışın ham seri veya SOL
JSONL kaydını okur. `--qemu` seçeneği G6'ya özgü dört kuralı sayarak
atlar. AHCI portu 0, NVMe kesme yolu, yazılabilir RAM diski ve kabuk
her iki ortamda da aranır. Yasak desenler bütün kayıtta aranır.
Açılış kaydını kasıtlı hatalı kabuk komutlarından önce sonlandırın.
Çıkış kodları başarı için 0, eksik veya yasak satır için 1, biçim
veya okuma sorunu için 2'dir.

## USB klavye geçişi

İkinci turda QEMU'nun 1.1 portundaki klavye çıkarılıp yeniden takılır.
Kâhin, konukta HID seçiminin önce kalkmasını ve sonra geri gelmesini
bekler. Arada seri komut, sonrasında yalnız USB tuşlarıyla `echo usb`
çalışır. TCP istemcisi bu sırada bağlantı doğrulamayı sürdürür.

## Günlükler arasındaki fark

`python3 tools/g6/kapi_denetle.py yeni --onceki eski` ile aynı tür
açılışları karşılaştırın. Yeni ve kaybolan satırlar ayrı listelenir.
Satır sırası, tekrar sayısı, boş satırlar ve SOL kayıt zamanları
karşılaştırmayı etkilemez. Konuğun kendi zaman damgaları satırın
parçasıdır. Çıkış kodunu güncel kaydın kapı sonucu belirler.
