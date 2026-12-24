# Dalga 89 bulguları

## A · RAMFB

16 MiB ARM heap üzerinde 14.745.600 baytlık tahsis başarısız olunca iki
istek de (1024 ve 2560) 640×400 döndü. Önceki kiplerde eski 8.294.400
bayt korundu. Yalnız QEMU virt'in 2560×1440 RAMFB kipi, blok DMA'dan
1 MiB sonra başlayıp 0x43f10000'de biten alanı kullanır. RAM tabanı,
boyu ve DTB kesişimi denetlenir. Bu, virt'teki sabit DMA yerleşimine
bağımlıdır. Fiziksel donanıma ilişkin sonuç çıkarılamaz. Türkçe imleç
hareketi, arama ve kaydın ardından her iki mimaride içerik ğüşıöçİnot.

## B · Giriş ve pencereler

- İki ayrı ARM konuğunda görünür odak, taşıma, boyut, ayarları açma ve
  kapama sonrası RAMFB başlıkları, boyut imi ve CRC'li FAT kaydı denetlendi.
  Kayıtların SHA-256 değeri dffa45578fb2643c44e7998ca8f9659e41fca1b7dde16a0b14cf32f3dc336d16.
  Bu karma ekranın veya bütün uygulama iç durumlarının karması değildir.
- 32 tanıtıcıda 10 klavye ve 11 tablet olayı eksikti. 64'te ilk 60,009 sn
  kayıpsızdı. Aynı sınama yük altında geciken çiftleri bir anda gönderince
  45/45 eksik çıktı. Gönderim çiftleri artık en az 3 ms aralıklı.
  QEMU reddettiği raporu konuğa bildirmediği için tanıtıcı farkını dışarıdan
  sayıyoruz. Üretim sürücüsünde bu olaylar için sayaç yok.
- Tohum 89, ARM64 KVM, 419 açma, 409 geçiş, 416 boyut, 400 kapama ve 356
  taşıma. Her adımda aynı 8.294.416 baytlık RAMFB bloğu, beklenen tam z
  sırası ve son öğede odak. 2.033.104 baytlık heap üst uç farkı, canlı
  tahsis sayısı değildir. Sürüklemede kapatma yerel testte, çökme ise ayrı
  x86 deneyiyle sınandı. Serbest oturum 32, sabit terminal dizilimi 16 yuva.

3 ms sınırıyla 60,109 sn'de 34/34 kayıp tekrarlandı. Son düzenlemede
gönderici 16 çiftte bir iki halka için yer denetler. İlk ölçümde en fazla
18 bekleyen rapor, 60,010 saniyede 15.000 Shift ve 15.000 mutlak X,
0/0 eksik. Fazladan tek 64 tuşluk rapor reddedildi, sonraki iki çift
işlendi. Bu akış denetimli bir hız ölçümüdür. Ana makine konuk vCPU'sunu
uzun süre çalıştırmadığında serbest gönderimde kayıpsızlık sağlanamadı.

## C · x86 TCG · 1024×768 · PID 1

İlk 356 turdan sonra 357. turda Dosyalar görünürken Görüntüleyici
başlığı beklenen karmayı vermedi. İki tık arasında en çok 40 konuk
vuruşu kabul ediliyor. Bu fark ölçülmediği için gecikme olası neden.
Uzun koşuda listeyi fareyle seçip Enter ile açıyoruz. Kabul89'daki
çift tıklama ayrı kaldı. Başarısız koşu aşağıdaki sürelerin dışında.

| Koşu | Saniye | Tur | Canlı çekirdek, bayt | Kullanıcı, bayt | Boş çerçeve | Açık FD | Son fare karesi p50 / p95 / en kötü, TSC |
|---|---:|---:|---|---:|---:|---:|---|
| H6 | 3602,610 | 1286 | 7834720–8359392 | 1805168 | 90515 | 0 | 438044,5 / 706869 / 7323138 |
| H6 ve 87 | 3603,372 | 1326 | 7834720–8359392 | 1805168 | 90515 | 0 | 432369,5 / 678742 / 7947081 |

Her iki koşuda da çekirdek üst sınırı 14.480.336, ikinci turdan sonra
kullanıcı üst sınırı 2.032.528 bayt. Kapanışta fiziksel harita ilk
haritaya eşit, boş çerçeve 94.109, canlı kullanıcı baytı sıfır.
İkinci koşuda her dakika TCP yuvası ve soket sıfır. Sızıntı gözlenmedi.
Dalga 87 ilk saati ısınma sayıyor. 60 örneğin sonucu KISA, uzun dönem
eğilimi değerlendirmek için yetersiz. Yerel z89e7c020ffc8d5.jsonl SHA-256
57e9b4c11330594b481b88166815533a63b70bf7e53586fec64bc760bd5af58e.

`make -j1 masa89_1s` bir saat, `make -j1 masa89_8s` sekiz saat.
İkincisi dayanıklılık sınıfında. Her turda H6 TUR ve H6 KARE,
her dakika build/kabul89 altında yeni koşuya ait aynı JSONL dosyasına
bir örnek yazılır. Yeniden başlatma yeni bir dosya açar.
`python3 -B tools/yuk/kabul_egilim.py DOSYA --dakika 480` kararı yineler.

### Fiziksel seri konsol için hazırlık

Fiziksel koşu yapılmadı. Etkin 1024×768 masaüstünde seri tur için
`python3 -B tools/g6/masaustu_oyna.py --baglanti "$SERI" --gunluk build/h6.seri`.
Beklenen seri sıra `H6`, `MASA KAYIT ACIK`, olay başına `MASA KUYRUK`
ve `MASA ISLENDI`, adım başına dört `EKRAN OZET`, `MASA KAYIT KAPALI`.
Seri tur G6'nın mevcut on adımını kullanır. QMP bellek ve kare tablosu
yalnız QEMU'da okunur. Sekiz saatlik seri yük için Dalga 87 kabul
belgesindeki hazır ortamla
`python3 -B tools/kosucu/kabul87_kos.py --dakika 480 --seri "$SERI" --ssh "$SSH_KOMUTU" --indir "$HTTPS_KOMUTU"`.
