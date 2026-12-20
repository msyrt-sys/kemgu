# Dalga 71 bulguları

## Üretim kapsamı

Güncel envanterde 59 hedef var. Kılavuz, yardım, ABI, sürücü kapıları, yüzey haritası,
kullanıcı programlarının güvensiz blok sayıları ve yerel girdilerden birebir üretilebilen
sürücü dosyaları denetleniyor. Eski betiklerin ek çıktıları geçici dizinde kalır.
Örneğin a1.py klavye testini birebir üretirken Türkçe klavye sürücüsünün güncel sürümünü
üretmiyor. Böyle bir sürücüyü betikten geri yüklemek elle yapılmış düzeltmeleri siler.

Aşağıdakiler otomatik yenileme dışında tutuldu.

- test/olcum/u045_taban.tsv ve kapsam_taban.tsv, tests/kosucu/kapsam40.tsv, bütçe ve
  izin tabloları bağımsız kabul ölçütleri. tools/kapi/guvensiz.tsv artışları reddediyor.
- tools/codex/f4.py Unicode 15.0.0, d2.py ve e1.py belirli sistem fontları, c6.py
  konağın /bin/true dosyası, b8.py mkfs.fat gerektiriyor. Linux başlıklarına dayanan
  Dalga 4 NVMe/ATA/USB fikstürleri ve kayıtlı QEMU izleri de temiz bir depodan
  platformlar arasında birebir üretilemiyor. Dış kaynak indirilmedi.
- Tarihî ekran görüntüleri, gözlem kayıtları, elle yazılan mutasyon tabloları ve
  derleyici korpusları yeniden üretilmiyor. 42–44 envanterlerindeki adlar yeni
  tarif dosyalarıyla denetleniyor.
- Kök .gitattributes için öneri betikte. Projenin Git ayarları değiştirilmedi.
  Dalga 71 bölüm 5'in açıkça istediği test/kapi_haritasi.d/*.tsv, eski tek TSV'nin yerini aldı.
- Yerel GNU make'in Windows_NT ayarı sınandı. Gerçek Windows ve mingw32-make sonucu yok.

## HDA gözlemi

Q35 ve PCI seri aygıtıyla açılışta Intel HDA, QMP'de BDF 32 çıktı. Üç keşif vardı.
SOL raporu bağlama bitmeden PCI_BAG 32 başlatılamadı HDA halkaları kurulamadı yazıyordu.
Ardından HDA_ADIM 7 bagli geldi. ESP'de aynı aygıt bağlı görünüyordu.
Çözümde açılış raporları ilk keşfin satırlarını kullanıyor. Kabukta sonradan istenen
canlı rapor yeniden okunabiliyor. Fiziksel G6 üzerinde ölçüm yapılmadı.

## QEMU yuva deneyi

GNU make -j10 üzerinde sekiz hedef ve bir ortak ARM önkoşulu ölçüldü.
Ekran, panik, heap uzatma, PAT, kapatma, süreç ABI, ARM bölüm ve FAT kabuk
kapıları kullanıldı. Geçici SHELL sarmalayıcısı aynı make iş sunucusu
altında QEMU sınıfı tariflerini üç dosya kilidiyle sınırladı.
Her iki kipte de aynı komutlar, aynı zaman kabuğu ve aynı çıkış kodu kullanıldı.
Yuva beklemesi duvar süresine dahil. Deney build altında, üretim tarifleri değişmedi.

| Sıra | Sınır | Duvar (sn) |
|---|---|---:|
| 1 | yok | 117,88 |
| 2 | 3 | 183,90 |
| 3 | 3 | 134,46 |
| 4 | yok | 129,32 |
| 5 | yok | 134,31 |
| 6 | 3 | 126,70 |

Altı koşumda da dokuz kapı ve sıfır hata var. Üç yuva medyanı 134,46 sn,
sınırsız medyan 129,32 sn. Bu örnekte 5,14 sn ek süre görüldü. Arka plan
yükü sabitlenmedi ve kapatma kapısında kullanıcı ELF derlemesi baskın.
Bu nedenle takım geneli için bir hızlanma iddiası yok. KEMGU_QEMU_YUVA eklenmedi.
