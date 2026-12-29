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
