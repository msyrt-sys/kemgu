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

### Altı uygulamanın iki yoldan kullanımı

Genişletilmiş [senaryoda](codex89_kabul.md) iki konuk aynı seçili
piksel alanlarını, `anot` baytlarını ve aynı CRC denetimli oturumu verdi.
Birleşik SHA-256 `ca2ef843baa29c45eff65ca9ad11fd506098b4b292c51be34cf5922e1db7a40e`.
Klavye ve fare yolları için 1024×768 ARM64 üzerinde örneklenen eylemler
sınandı. Her kip ve her iletişim kutusu için eşdeğerlik ölçülmedi.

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

## D · Akıcılık

`make -j1 calistir_x86_akicilik89 ORNEK89=20`. Kısa sürümde yol başına
4, ölçümde 20 tekrar. x86 TCG, 1280×800, NVMe FAT, ağ kartı yok.
İlk sürümde yalnız 2 MiB belge sınırı 4 MiB'ye yükseltildi. TSC farkı
her konukta kap_tsc_ms ile milisaniyeye çevrildi. Sürüklemede dört
profil aşaması toplandı. Tuşlarda işleyiciye girişten sunuma kadar
geçen süre ölçüldü. PSF hücre denetimi süre dışında, ilk örnek dahil.
p95 sıralamadaki 19. değer. Paylaşılan makinenin zamanlaması da etkiler.

| Yol | Önce p50 / p95 / en kötü ms | Sonra p50 / p95 / en kötü ms |
|---|---:|---:|
| 4 MiB belge | 1482,71 / 1568,82 / 1623,91 | 1301,10 / 1502,66 / 1597,34 |
| 400 dosyalı klasör | 811,41 / 1096,47 / 1112,77 | 314,56 / 405,18 / 452,87 |
| Terminali 12 piksel sürükle | 12,83 / 20,21 / 22,97 | 9,90 / 10,92 / 11,21 |
| Page Down ve Page Up | 12,13 / 13,89 / 14,59 | 12,30 / 21,76 / 23,80 |

- Dizin 1 yerine 4 KiB, dosya 1 yerine 16 KiB istekle okunuyor. Büyük
  metin yüklenirken satır başlangıçları aynı geçişte kaydediliyor.
  Sonda 65.536. satır da okunuyor. Çok sık satır sonunun getireceği ek
  indeks belleği bu 64 baytlık satırlarla ölçülmedi.
- Terminalin seçimsiz, geçmişe sarılmamış boş kuyruğu yeniden taranmıyor.
  Kaydırmada iyileşme yok, özellikle p95 arttı. Canlı hücrelere doğrudan
  erişim sürüklemede 13,02 ms, tüm odak yapısını kare başına kopyalama
  14,31 ms verdi. Bu iki denemeyi geri aldım.
- 60,763 sn, tek vCPU %2,189, süreç %2,633. 52 örnekte 48 HLT,
  100,04 Hz. TCG donanım kesme izinde 6079 kez yalnız 0x30
  (kem_apic_hw.kem, vektör 48). Test başka vektörü reddeder ve
  kesme sayısını konuk tık sayacıyla karşılaştırır.

### Birleşim sonrası tekrar

Aynı çekirdek ve derleyiciyle önce 309dba7b sürümündeki masaüstü
(4 MiB sınırıyla), sonra ek havuz dahil son masaüstü kodu derlendi.
Her yol için 20 örnek alındı. Boş satır sınırı artık ilk kullanımda
hesaplanıyor. Yük dalgalandığından iki tablo ayrı tutuldu.

| Yol | Önce p50 / p95 / en kötü ms | Sonra p50 / p95 / en kötü ms |
|---|---:|---:|
| 4 MiB belge | 1247,42 / 1383,10 / 1544,83 | 882,55 / 1132,39 / 1239,36 |
| 400 dosyalı klasör | 518,72 / 674,43 / 675,76 | 329,71 / 356,50 / 361,54 |
| Terminali 12 piksel sürükle | 13,60 / 57,31 / 87,58 | 12,04 / 16,05 / 16,31 |
| Page Down ve Page Up | 10,05 / 16,89 / 17,34 | 11,01 / 23,49 / 23,98 |

Kaydırma ikinci karşılaştırmada da yavaşladı. Boşta 60,852 saniyede
vCPU %1,808 ve süreç %2,12. 52 örneğin 49'unda HLT, 98,75 Hz.
Kaydedilen 6.007 donanım kesmesinin tamamı 0x30.

## C89-001 · Eşleşmede yapı sabiti

`build/codegen --check` ve `build/kemgu --check` için küçük girdi

```kem
yapı Yol { no: tam32; }
işlev al(y: Yol) -> sonuç<tam32,metin> { ver tamam(y.no); }
işlev ana() -> tam32 {
    eşleş al(Yol {no:1}) { hata(e)=>{ver 2;} tamam(n)=>{ver n;} }
}
```

Beklenen, adlandırılmış değişkendeki aynı yapı gibi kabul edilmesi.
Gelen P122, satır 4 sütun 20, çağrı argümanı için kapanış parantezi
bekliyor. `değişken y: Yol=Yol {no:1}; eşleş al(y)` ile aynı gövde
tip denetimini geçti. Derleyici kaynağı değişmedi.

## Ek havuz

- Kurulu x86'da F5 büyük dosya aktarımı 16 KiB bloklar ve kapatılınca
  bırakılan iki akış kullanıyor. İlk bloktan sonra, her 64 KiB'de ve
  yayından hemen önce Esc yoklanır. Yeni hedef özel açılır, kullanıcıya
  ait mevcut bir dosya silinmez. 64 KiB ve altında eski tek işlem devam
  ediyor. Uzun bir disk çağrısının ortasında kesme yapılmıyor. Kopya
  sırasında okunan Esc dışındaki girdiler işleme alınmaz.
- 4 MiB kaynak, 56 MiB dolgu, ESP ve iptal için bağımsız FAT okuyucusu
  kaynak baytlarını ve yarım hedef kalmadığını denetler. Normal kopya
  bayt bayt karşılaştırılır. Açık oturumdaki disk hatasında da ölçüt
  budur. Ani güç kaybı denenmedi.
- Açılışta ayar eksikse varsayılan ve bir bilgi satırı var. İçerik
  geçersizse ilk boş ayar0.bak…ayar15.bak yazılıp eşzamanlanır,
  sonra varsayılan yazılır. Yedekleme 64 KiB ile sınırlı. Okuma veya
  yedekleme başarısızsa asıl dosyaya yazılmaz. Önceki yedek korunur.

## 1.0 sonrası

Bu koşuda H5 ve H6 dışında özellik eklenmedi.
