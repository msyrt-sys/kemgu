# Dalga 208 · Tam takım süresi ve kapsamı

## Tahmin

74 dakikalık koşumun iş sayısı, konak yükü ve kapı dökümü bulunamadı. Eski `ham.txt` dosyasında 1.518 tarif 3.681,595 saniyeye yayılıyor. `calistir_arm_http111` ve `calistir_arm_oturum104` başarısız. Kök işlerin süre toplamını 74 dakikaya böldüğümüzde yaklaşık üç eşzamanlı iş çıkıyor. Bu yüzden üç etkin yuva ile karşılaştırma bir kalibrasyon. Bağımsız doğrulama için entegrasyon koşumunun zaman dökümü gerekli.

Paralel koşum kuralı gereği tam takım başlatılmadı. J, benzetimdeki make yuvası sayısı. Model 12 CPU payı, 16 GiB bellek, 2 GiB konak rezervi, iş başına 1 GiB ve konuk paylarını kullanıyor. Kotayı bekleyen kabuk yuvasını tutuyor. Süreler dakika.

| J | Eski | Yeni sıra ve kota | Yeni sıra, kota ve ayrı ölçümler |
|---:|---:|---:|---:|
| 3 | 74,19 | 75,18 | 73,06 |
| 4 | 56,45 | 57,64 | 55,99 |
| 6 | 40,88 | 42,75 | 41,49 |
| 8 | 36,20 | 38,71 | 36,91 |
| 10 | 34,98 | 37,52 | 36,13 |
| 12 | 36,06 | 37,61 | 35,70 |

**On yuvada 36,13 dakika, üç yuvada 73,06 dakika.** Eski sıranın on yuvadaki tahmini 34,98 dakika. Bu düzeyde yeni süreler, ek yalıtımın maliyetini bütünüyle karşılamıyor. 40 dakika altı tahmin yüksek eşzamanlılığa bağlı. Aynı J değerinde sessiz ölçümler ek maliyet getiriyor. Üç yuvadan çok yuvaya geçişin etkisini yalnız sıralamaya mal edemeyiz. Seri sürücü ve konak şemsiyelerinde alt make süreleri ikinci kez eklenmedi. Sonradan eklenen alt hedefler bu eski duvar sürelerinin içinde olmayabilir. Önbellek sıcaklığı, makine paylaşımı, TCG/KVM farkı ve işler arası çekişme sabit kabul edildi.

## Harita ve en pahalı 30 hedef

`test/olcum/takim208.tsv` kök ve alt yapım tariflerini ayrı gösterir. Komutsuz şemsiyenin kendi süresi sıfır. `sn` tarihsel süre veya eksik girdinin tekil ölçümü. `sonra_sn` yalnız başarılı yeni ölçümdür. `pay` 12 pay içindeki kabul maliyeti. `CPU_sn` bu dalda profillenen işlemin kullanıcı ve sistem CPU saniyeleri toplamıdır. Aynı profilin duvar süresi `ölçüm_sn` sütununda. CPU oranı hesaplanırken bu süre kullanılır. Bütün make çağrısını ölçen örneklerde önkoşullar da dahildir. Çizgi o işlem için ayrı CPU kaydı bulunmadığını gösterir. Eski yüzde örnekleri [182 ölçümünde](codex182_bulgular.md) bulunuyor.

| Sıra | Hedef | Katman | Önce sn | Sonra sn | Pay | CPU sn |
|---:|---|---|---:|---:|---:|---:|
| 1 | `kurulum_komutlari` | kök | 624,28 | 505,33 | 2 | 552,67 |
| 2 | `calistir_x86_surucu_seri` | kök | 455,81 | — | 2 | — |
| 3 | `calistir_kem_os_arm_ag` | kök | 342,17 | 187,60 | 2 | 238,77 |
| 4 | `calistir_bm_x86_boru` | kök | 296,70 | 251,17 | 2 | 332,32 |
| 5 | `calistir_surucu_konak` | kök | 223,01 | — | 3 | — |
| 6 | `calistir_bm_x86_ekran_fare_bolum_ps2` | kök | 222,00 | 182,62 | 2 | 163,83 |
| 7 | `akis184_arm` | kök | 200,65 | — | 2 | — |
| 8 | `calistir_arm_surucu_ssh` | kök | 184,46 | — | 2 | — |
| 9 | `calistir_bm_x86_tftp_teshis` | kök | 178,80 | — | 1 | — |
| 10 | `calistir_x86_surucu_kabuk` | kök | 177,77 | — | 3 | — |
| 11 | `surum143_prova` | alt | 175,02 | — | 2 | — |
| 12 | `calistir_bm_x86_kabuk_tahliye` | kök | 168,89 | — | 2 | — |
| 13 | `calistir_dizi_sinir_test` | kök | 154,50 | — | 2 | — |
| 14 | `calistir_masa139` | alt | 154,24 | — | 2 | — |
| 15 | `calistir_gunluk_masa127` | kök | 149,79 | — | 2 | — |
| 16 | `kesinti93` | kök | 142,44 | — | 2 | — |
| 17 | `calistir_kem_os_pc_matris_mbr` | kök | 137,06 | — | 2 | — |
| 18 | `calistir_bm_x86_disk` | kök | 135,06 | — | 3 | — |
| 19 | `calistir_bm_arm_es101` | kök | 128,46 | — | 2 | — |
| 20 | `calistir_ortak_kur` | kök | 126,72 | — | 2 | — |
| 21 | `calistir_bm_x86_kabuk14_1` | kök | 126,63 | — | 2 | — |
| 22 | `calistir_bm_x86_tcp_kayip` | kök | 126,37 | — | 1 | — |
| 23 | `calistir_kem_os_pc_matris_gpt` | kök | 124,81 | — | 2 | — |
| 24 | `calistir_bm_x86_uefi_kabuk` | kök | 123,05 | — | 2 | — |
| 25 | `calistir_bm_x86_surec` | kök | 121,91 | — | 2 | — |
| 26 | `calistir_hizmet111` | kök | 118,19 | — | 1 | — |
| 27 | `calistir_asan_denetim` | kök | 115,07 | — | 2 | — |
| 28 | `akis184_x86` | alt | 112,56 | — | 2 | 94,20 |
| 29 | `calistir_bm_x86_kabuk` | kök | 112,12 | — | 2 | — |
| 30 | `calistir_bellek_bitti` | kök | 111,62 | — | 2 | — |

Eski grafın en uzun zinciri `kurulum_komutlari → calistir_kurulum` (624,31 sn). Ortak ARM imajı, ağ ve masaüstü kapılarının önkoşuludur. Kök ölçümlerinde daha önce üç kez görülen ARM üretiminin iki kopyası dış şemsiyelerin içindedir. Bunun için 182 sayım kuralı korunuyor. Yeni sıralamada tek paylı uzun işe en az iki paylı sürenin önceliği verilir. Yerel medyan tohumdan önce gelir.

### Ürün ve açılış tekrarı

Ayrı bir tarihsel günlük olan `tk115c.log` içinde çekirdek için 34 üretim, 32 farklı anahtar ve 155 isabet var. Aynı anahtar en çok üç kez üretilmiş. Kullanıcı ELF'lerinde 140 üretimin 140'ı farklı anahtarda ve 4.287 isabet var. Süreç OVMF günlüğünde 22 senaryo için 160 açılış, ilkler dışarıda 138 tekrar var. En sık çocuk 12, hesap ve arka 11'er. Bunlar senaryo adlarıdır. Disk içeriklerinin eşliğini ve her tekrarın gereksiz olduğunu göstermez. Tekrar sayıları korunuyor.

`urun208.py` tarihsel RAMFB imajı ve simgeli ELF'i, IR paket nesnesi, ek kaynak ve ikiliyi tek depo altında gruplar. Araçlar, üretici kodu, bayraklar, çalışma zamanı, doğrudan kaynak ve modüller içerik anahtarına girer. Bilinmeyen gömülü dosya özel üretime gider. Okuyucu her grubu anahtar ve içerik damgasıyla doğrular. Eksik ya da bozuk grup başarısız olur. Değişebilir diskler bu depoya girmez.

### Parçalama ve ölçüm koşulları

- Boru üç bağlı kabuk senaryosunu aynı diskte korur. ABI, betik ve metin ayrıdır. Tek işlemci kipinde beş ek ELF ve derleme deneyi de koşar.
- PS/2 turları 1, 2–5 ve 6–10 olarak ayrıldı. İlk tura ait kapanış ve dört ek açılış bir kez yapılır. Disk, QMP, UART ve fsck alanları ayrı.
- ARM ağda imaj karşılaştırması korundu. Her farklı imaj için kabuk, ağ ve masaüstü sınanır. Token ile diğer işler bitince LLVM iki işçiyi kendi kullanır. Aynı programın üretimi ve yürütmesi sıralı.
- Kurulumda boş ev ve temiz klon korunur. ARM ve x86 diskleri ile görsel doğrulamaları birbirinden bağımsız. Akış184'te ELF üretimi eşzamanlı, FAT ekleme sırası sabit. Seri QMP ve konak sürücü şemsiyeleri alt make iş sunucusunu kullanır.
- Linux'ta çok işli make çağrısında ilgili kâhinlere iki işçi verilir. Tek işte sıra korunur. `KEMGU_208_IS=1` veya `2` ile ayrıca seçilebilir.
- Ölçümlü Linux koşucusunda ARM zaman oranı, SMP kilit ilerlemesi ve paralel asal hızlanması diğer işlerin CPU tüketimine duyarlı olduğu için 12 pay ister. Önceki HTTP111, oturum104, SMP ve açılış süresi deneyleri aynı ayrı sırada kalır. Başka ağaçların yükü bu havuzun dışında.
- MCS, UART değişikliği veya süreç çıkışıyla uyanır. QMP örnek anı ayrıca korunur. Oturum104 her tuşun maskesini ve sonraki boş hücreyi bekler. Bağlantı protokolü gecikmeleri ile süreli yük ve örnekleme aralıkları korunur.

### Dalga içi örnekler

İki işçili kapılardan PS/2 182,62 sn, boru 251,17 sn ve temiz klon kurulum 505,33 sn sürdü. Sonuncusunda yönetici ve fiziksel aygıt adımları kapsam dışı. ARM ağda ilk parçalama 271,84 sn sürdü. İkinci dağıtımda panik0, borulu döküm yardımcısını beklerken beş saniyeyi aştı ve kapı düştü. Yalnız beklenen panik için 182 ile aynı süreç sınırı kullanıldı. Sinyal, boş standart çıktı, tanı ve beş saniye denetimleri korundu. Son koşum 187,60 sn, iki başarılı günlükte aynı 123 program. RAMFB önbelleği de ısındığından bu fark yalnız parçalamayı ölçmüyor.

MCS dört grupta 400/400 geçti. ARM paralel asal deneyi iki kez CPU=0,79 ile ölçüm dışı kaldı. İşlevsel sonuçlar geçti, hızlanma için geçerli örnek yok. Oturum104 içinde giriş dışındaki dört senaryo ve ayrı ARM86 denetimi başarılı.

## Kayıp ve bozulma denetimi

`kanit208.py` kök ve alt make erişimi, 167 senaryo ayrıştırıcısı ve 158 tam takım envanteri üzerinden adları karşılaştırır. Önce ve sonra listeleri `build/kanit208/` altında. Önceki 436 kapının tamamı yerinde. Tek ek 208. 238 senaryo çağrısı ve 239 bozma kaydı tekrarıyla eşit. Bu statik denetime ek olarak çalıştırılan parçaların günlükleri ayrı karşılaştırılır. Çalıştırılmayan kapıların fiili kapsamı entegrasyona kalır.

Dört bozma önce sağlam kopyada, sonra yalnız bir değişiklikle aynı birim sınamasında çalıştırılır. Atlanan parça, bayrak eksiği, aynı boyda bayat ürün ve yutulan 17 dönüşü ayrı ayrı reddedilir. Yükleme hatası başarı sayılmaz. 158'in genel taraması yeni bozma yardımcısını tek dolaylı aday olarak listeliyor. Bu satır 239 tam takım kaydına dahil değil.

## Kalanlar

**C208-001 · ARM oturum104**. Tabandaki `tests/qemu/oturum104.py` 114. satırda, yeni sürüm aynı terminal kâhininde kalıyor. Doğru girişten sonra deneme sayacı sıfır, konuk olay bekliyor. Görev çubuğu çizilmişken kilit paneli ve sekiz yıldız görünmeye devam ediyor. `test/kullanici/masaustu.kem` içindeki kilit dönüşünde tam ekran hasarı ekleniyor ve çubuk çiziliyor. Terminal alanının sunumu incelenmeli. Derleyici kusuru olduğu doğrulanmadı. Önbellek kapalı taban tekrarı da kırmızı. Ürün kodu ve eşik değiştirilmedi.

## Yeniden deneme

```sh
make -j1 calistir_takim208
python3 -B tools/kosucu/benzet208.py
python3 -B tools/kosucu/kanit208.py --taban 4ede3f827
```

Ham zaman dosyalarıyla yeniden üretmek için `harita208.py` girdileri sırasıyla eski döküm ve eksik tarif ölçümleridir. `--profil` birleştirilmiş profil JSON'unu, `--sonra` yeni süre dökümünü, `--gunluk` tekrar günlüğünü, `--tsv` çıktı yolunu alır. Çalıştırma ayrıntıları [ilerleme notunda](../../otomasyon/chatgpt/codex208_ilerleme.md).
