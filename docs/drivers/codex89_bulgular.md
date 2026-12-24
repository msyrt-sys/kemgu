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
