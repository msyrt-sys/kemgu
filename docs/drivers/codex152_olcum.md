# Dalga 152 · Açılış ve bekleme envanteri

Taban `50799fad`. Görevdeki ilk 25 satırın 24'ü
`test/bm_x86_surec_harness.sh` üzerinden geçer. Sayılar tek derleyici
içindir. Make değişkenleri `Makefile:5259–5349,5403,5422,5463,5748,5770`
ve `tests/drivers/mk/147-onbellek.mk` üzerinden açıldı.

## Sabit süreler ve olaylar

Satır numaraları tabana aittir. Aşağıdaki sekiz saniyelik pencereler
`tests/qemu/protokol_suresi.py:3` (D-747) ve
`surec_kahin.py:88–93` ile tanımlı. `bekle.py:167–173` pencere boyunca
örnek alır. İstem gelir gelmez dönmek, ikinci xHCI zaman aşımında oluşan
heap artışını veya beklenmeyen seri çıktıyı kaçırır.

| Kapı son eki | Kaynak (tests/qemu) | Açılış başına | Toplam alt sınır |
| --- | --- | --- | --- |
| duzenle | duzenle_kahin.py:54 | heap | 80 sn |
| dosyalar_bolum_gezgin | duzenle_kahin.py:140 | heap | 80 sn |
| v1_kesinti, v1_tam_bolum_1 ve 6 | v1_kahin.py:23 | heap | 80 + 40 + 40 sn |
| kabuk14_1 ve 6 | kabuk14_kahin.py:58 | heap | 40 + 40 sn |
| ekran_fare_bolum_usb | surec_kahin.py:224 | heap ve seri | 80 sn |
| surec | surec_kahin.py:187 | yalnız USB ve PS/2 tuş turları, seri | 16 sn |
| kaynak_cocuk_bolum_1 | kaynak14_kahin.py:39 | yalnız 1. açılış, heap ve çerçeve | 8 sn |
| buyuk_elf | surec_kahin.py:452 | yalnız 1. açılış, heap | 8 sn |

Diğer süreç kapılarında bu pencere yok. Toplam 512 sn. Sabit uzunluktaki
girdiler ve koşullu beklemeler ayrıca sayılmalı.

* `oturum104.py:32` virtio klavyeyi taşırmamak için tuş öncesi 20 ms
  bekler. Kurulumun ARM kolu `tools/kapi/sanal.py` içinde tek Esc
  gönderir. Aynı dosyadaki 165. satırın uzun deneyi bu kapıda çağrılmaz.
* `duzenle_kahin.py:115,118` fare hareketi ve iki bas/bırak arasında
  iki konuk tiki ister. `dalga12_kahin.py:346` PS/2 geçişinde aynı
  sayacı kullanır. `bekle.py:208–211` üst sınırı 5 sn tutar.
  `tus.py` içindeki 2 ve 12 ms, QEMU sanal saatinde tuşun basılı kaldığı
  süredir. Bırakma ve tüketim ayrıca doğrulanır.
* `bekle.py:164` koşul sağlanmadıkça çalışan yoklama uykusudur.
  `kaynak14_kahin.py:33,48,59` OLC_HAZIR, BAS ve SON satırlarını
  10 ms aralıkla okur. Her açılışta 201 fırsat vardır. Sınırlar
  sırasıyla 15, 5 ve 15 sn. `surec_kahin.py:310–312` ise PID'yi de
  ölçer. Yalnız seri sonunu beklemek, PID ilerlemesi denetimini kaybettirir.
* `dalga12_kahin.py:206,405`, `v1_kahin.py:41`,
  `tests/drivers/uart/dalga36_pty_qemu.py:43` ve
  `tools/kapi/sanal.py:134` süreç çıkışını toplar. Süreli wait çağrıları
  süreç çıkınca hemen döner. S5 satırı ve QEMU çıkışının ayrı sınırları var.
  `test/calisma_dizini.sh` içindeki yeniden deneme yardımcılarını süreç
  tarifi çağırmaz.

## Hangi iş yineleniyor?

* `surec_kahin.py:394–402` aynı program sözlüğünü her açılış için
  yeniden FAT, ESP, USB GPT, NVMe GPT ve SATA MBR'ye dönüştürür.
  `surec_imaj.py` içindeki dizin ekleme sırası kısa adları ve kümeleri,
  `dalga12_imaj.py` içindeki dosya kökü bölüm kimliğini etkiler.
  Aynı girdileri paylaşan örnekler iki yarım kapı, gezgin ile gezgin-salt
  ve v1-kesinti, ayrıca aynı kapının turlarıdır. Aynı dosya adlarının
  aynı içerik olduğu varsayılamaz. İki bağımsız soğuk çağrıda
  `03b59250cab2` çekirdekleri cmp ile eşleşti, EFI özetleri farklıydı.
* `D147_TAR` tek make içinde 13 tüketicide çekirdek, EFI ve merhaba'yı
  paylaşır. Ayrı make çağrılarında iki soğuk istek de aynı çekirdeği
  derleyebildi. Sıcak çekirdek deposu farklıdır. Kabuk tahliyesinde
  65.536 eşiği ve tek açılışta 150 süreç zorunludur (D-846, D-1031).
  Matrisin 50 süreci aynı deney değildir.
* Dalga 13 ilerleme kaydı satır 20, sekiz senaryonun dosya ve yazma
  ile ona tamamlandığını belirtir. Dalga 14 bulguları satır 32 ve 94,
  sekizinci açılışta xHCI, üçüncü açılışta ELF kısa okuma ve okuma
  planı hatalarını kaydeder. Aynı girdilerle taze seri geçebilmiştir.
  Dalga 14 ilerleme kaydı satır 29 ve 51, aygıt başına on açılışı,
  10 × 100 çocuk ve 10 × 5 kaydı tanımlar. 1–5 ve 6–10 ayrık
  aralıklardır. İlk açılışa özel kontroller korunmalıdır.
* V1 kesintisi ikinci kayıtta gücü keser, normal V1 gezgine döner ve
  komutlar çalıştırır. Gezginin NVMe salt okunur ve USB yazılabilir
  yolları ayrıdır. Arka planın ek `is_kahin.py` oturumu iş denetimidir.
  Boru tek ve dört vCPU ile çalışır. Betik sonrası yeniden açılış
  .kabukrc kalıcılığına, ramdiskin ikinci açılışı /ram kaybına bakar.
  Yalnız tek işlemcili boru Dalga 54–57 yoluna girer.
* `kurulum_komutlari` boş yerel klonda belgelenmiş derlemeyi, iki
  ilk program çıktısını ve LSP'yi sınar. İmaj komutu ARM, USB ve sanal
  PXE oturumları açar. Ardından farklı aygıtlarla iki grafik oturumu
  gelir. Klon dışından hazır derleyici taşımak ilk kurulum iddiasını
  bozar. Burada ve süreç grubunda kapılar arası oturum birleştirilmedi.

## Ölçülen aşamalar

ARM64 konak, x86 TCG, 29 Aralık. Her satır ayrı
`make -j1 -o selfhost/konak.kem calistir_bm_x86_<ad>`. En çok iki
bağımsız tarif aynı anda çalıştı. İlk hesap ve kabuk14_1 soğuk başladı.
Süreler saniye, make toplamı bir saniye çözünürlükte. Çıkış make'e ait.
Başarısız satırlar yalnız hataya kadarki işi gösterir.

Ölçüm için bu çalışma ağacının `build/d152/sitecustomize.py` dosyası
yalnız ilgili Python girişlerinde çağrıları sardı. Monotonik saatle
aşamalar arasında geçiş yapıldı. İç içe süre iki kez eklenmedi.

* Hazırlık, make toplamından kâhin süresi çıkarılarak bulundu. Kâhinin
  ek ELF derlemeleri hazırlığa geri eklendi. Bu sütunda make, kabuk,
  çekirdek, kullanıcı ELF'leri, varsa saf test ve temizlik de var.
* İmaj, imajlar/images ve hazirla_uefi. Açılış, boot girişinden Console
  kurucusunun sonuna kadar. Sabit, gozle içindeki tüm örnekler.
  Kapanış, shutdown ve boot bağlamından çıkış. V1 kesintisinde QMP
  quit ve wait, kesinti deneyinin içinde. Kapanış sütununa yalnız
  bağlam çıkışı yazıldı.
* Konuk işi, açık oturumun kalan duvar süresi. QMP, ekran karşılaştırması
  ve tuşlar da dahil. Konak, oturum dışı kâhin işi ve açıkça çağrılan
  fsck. Kaynağa gömülü diğer disk okumaları çağrıldıkları evrede.
* E/D, `bekle._bekle` girişinde etkin vCPU saati ve duvar saati seçilen
  çağrı sayıları. Etkin saatin de duvar üst sınırı var. B, dosya
  bildirimi kurulan çağrılar. Bunlar uyku veya kesme adedi değildir.

| Kapı | Çıkış | Toplam | Açılış adedi | Hazırlık | İmaj | Açılış | Sabit | Konuk | Kapanış | Konak | E/D | B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| duzenle | 0 | 293 | 10 | 4,4 | 4,7 | 80,1 | 80,4 | 109,5 | 3,7 | 10,1 | 4790/10 | 60 |
| boru | 2 | 202 | 6 | 19,5 | 3,3 | 58,0 | 0,0 | 113,4 | 3,3 | 4,4 | 2724/6 | 144 |
| v1_kesinti | 0 | 301 | 10 | 4,0 | 5,7 | 97,3 | 80,4 | 91,9 | 0,0 | 21,6 | 3490/10 | 50 |
| kabuk_tahliye | 0 | 285 | 1 | 54,0 | 0,6 | 11,1 | 0,0 | 216,6 | 0,4 | 2,4 | 12562/1 | 154 |
| ekran_fare_bolum_usb | 0 | 266 | 10 | 6,8 | 7,3 | 112,9 | 80,7 | 39,6 | 5,0 | 13,9 | 2020/10 | 40 |
| dosyalar_bolum_gezgin | 0 | 297 | 10 | 3,0 | 5,1 | 109,9 | 80,5 | 81,4 | 4,7 | 12,3 | 3220/10 | 60 |
| cok_surec_arka | 0 | 227 | 11 | 6,5 | 6,4 | 89,4 | 0,0 | 108,3 | 3,9 | 12,5 | 4615/11 | 190 |
| kabuk14_6 | 0 | 272 | 5 | 4,1 | 2,2 | 46,5 | 40,3 | 170,2 | 2,4 | 6,3 | 6070/5 | 220 |
| kabuk14_1 | 0 | 1056 | 5 | 755,9 | 3,5 | 44,9 | 40,3 | 201,7 | 2,5 | 7,2 | 6070/5 | 220 |
| surec | 0 | 258 | 10 | 5,4 | 4,7 | 96,2 | 16,2 | 117,5 | 4,1 | 13,9 | 6471/10 | 101 |
| cok_surec_cocuk_bolum_1 | 0 | 200 | 5 | 6,9 | 2,3 | 40,1 | 0,0 | 142,8 | 1,6 | 6,4 | 2265/5 | 45 |
| v1_tam_bolum_1 | 0 | 166 | 5 | 4,4 | 2,8 | 44,1 | 40,2 | 63,2 | 1,4 | 9,8 | 2970/5 | 70 |
| cok_surec_hesap | 0 | 408 | 10 | 138,8 | 6,1 | 124,9 | 0,0 | 114,9 | 4,0 | 19,3 | 1910/10 | 50 |
| v1_tam_bolum_6 | 0 | 152 | 5 | 2,0 | 1,0 | 45,2 | 40,3 | 54,7 | 1,9 | 6,9 | 2970/5 | 70 |
| cok_surec_cocuk_bolum_6 | 0 | 231 | 5 | 2,8 | 2,8 | 53,5 | 0,0 | 162,0 | 1,6 | 8,3 | 2265/5 | 45 |
| klavye16 | 2 | 39 | 1 | 2,7 | 0,2 | 5,7 | 0,0 | 30,1 | 0,0 | 0,1 | 752/1 | 14 |
| dosyalar_bolum_gezgin_salt | 0 | 174 | 10 | 3,8 | 3,6 | 97,6 | 0,0 | 53,9 | 3,2 | 12,0 | 2400/10 | 50 |
| kaynak_editor_bolum_1 | 0 | 149 | 5 | 2,7 | 1,4 | 42,7 | 0,0 | 97,0 | 1,2 | 3,9 | 4760/5 | 50 |
| buyuk_elf | 0 | 162 | 10 | 9,5 | 5,0 | 82,8 | 8,1 | 41,0 | 3,4 | 12,2 | 2741/10 | 60 |
| ramdisk | 0 | 153 | 8 | 3,0 | 2,9 | 75,3 | 0,0 | 65,0 | 3,5 | 3,3 | 2817/8 | 109 |
| kaynak_cocuk_bolum_1 | 0 | 202 | 5 | 3,1 | 3,4 | 41,7 | 8,0 | 137,4 | 2,2 | 6,2 | 5001/5 | 25 |
| kaynak_editor_bolum_6 | 0 | 145 | 5 | 6,8 | 2,2 | 38,8 | 0,0 | 91,7 | 1,3 | 4,1 | 4760/5 | 50 |
| smp_surec_boru | 0 | 157 | 5 | 4,2 | 2,3 | 44,3 | 0,0 | 100,7 | 2,3 | 3,0 | 2667/5 | 141 |
| kaynak_cocuk_bolum_6 | 0 | 232 | 5 | 6,0 | 3,3 | 56,1 | 0,0 | 156,7 | 2,4 | 7,4 | 5000/5 | 25 |

### Kurulum komutları

`make -j1 -o selfhost/konak.kem kurulum_komutlari` 2.090 sn, çıkış 2.
İlk ölçüm sarmalında Path türü hatası klon öncesi yakalandı ve düzeltildi.
Tablo boş klondan yeniden başlayan çağrıya ait. Kurulum temiz ortam kurar.
İç çağrılara Python ölçüm kancası aktarılmadığı için iç içe aşamaların
bekleme sayısı ve ayrı açılış/kapanış süresi bilinmiyor.

| Aşama | sn | Sınır |
| --- | ---: | --- |
| Yerel klon | 3,31 | git clone |
| Derleme | 1682,77 | make all build/kdl_runtime.o |
| Konak | 1,68 | Kılavuz, örnekler, LSP ve diğer işlemler |
| İmaj komutu | 339,22 | make kurulum_imajlari, ARM önkoşulları, USB ve PXE oturumları dahil |
| Grafik oturumu | 62,81 | ARM açılışı, örnekler, ekranı bekleme ve kapanış |

İmaj komutunda ARM önkoşulunun beş QEMU süresi 1,098 / 1,207 / 1,786 /
2,072 / 1,463 sn. ARM seri örneği 0,423 sn. USB günlüğü 06.39.04'te,
PXE günlüğü 06.39.14'te açıldı. PXE masaüstü hazır iletisi 06.39.37'de
geldi. Sonraki ARM grafik konuğu 61,131 sn yaşadı. Seri kabuk ve
`baslat masaustu oturum` görüldü. Terminal 1 hücresi 60 sn içinde
eşleşmedi. Bu süre koşullu zaman aşımıdır. Sabit Esc gecikmesine
ve son x86 grafik oturumuna ulaşılamadı. İki yönetici bloğu ve bir
fiziksel USB bloğu kılavuz gereği çalıştırılmadı.
