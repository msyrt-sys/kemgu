# Dalga 83 · Bulgular

## Derleyici

Yeni ve küçük bir örnekle doğrulanmış C83-xxx derleyici kusuru bulunmadı.
Zaman aşımından ya da ölçülemeyen süreden derleyici sonucu çıkarılmadı.

## Teslimi etkileyen bulgular

1. `calistir_bm_x86_smp_bellek` tam takımda dört vCPU keşfinden sonra 150 sn
   sınırına ulaştı. `tests/qemu/smp_kahin.py` içinde beklenen her işlemci
   için 10.000 ver/iade işlemi. Son durumda QEMU hâlâ çalışıyor, tamamlanma
   kaydı yok. Seçici koşumda dört sayaç da 10.000, çerçeve bit haritası aynı.
   Aynı süre sınırıyla tam takım sonrası ayrı tekrar da geçti.
2. `sure_takimi.py` ölçüm geçmişi kırmızı. ARM SMP paralellik ve x86 açılış süresi
   art arda 12 takımda ölçülemedi. ARM SMP sayacı 3. Bu koşumda ARM paralellik
   ve 4/8 vCPU örneklerinde CPU=1,00, x86 açılışında çekişme 6.
   Bu ölçümlerden hızlanma çıkarılmamalı. Sayaçlar sıfırlanmadı.
3. Kılavuzdaki yazılabilir bağlama isteği eksikti. Komut eklendiğinde tüm
   bölümün değişmezliğini isteyen ilk sınama kırıldı. Bağlama ayrılmış
   sektörlerdeki BPB ve günlüğü güncelleyebilir. FAT ile veri bölümünü bayt
   bayt denetleyen ve onarım öncesi üç yetim kümeyi yeniden sayan sürüm geçti.
4. Sürücü lint içindeki Dalga 43 ve 44 kapsam listeleri görev 83 yollarını
   tanımıyor. Yeni görev kapsamı ayrıca denetlendi. Eski araçlar kapsam dışı.

## 1.0 sonrası

H1(d) ve H6 dışındaki uygulama seti kararları bu dalgaya alınmadı.

## Önerilen LOOP metni

G80 · Derleyici boyutu kaldırıldı. 625 çift tek girişe indi, altı farklı
girdi korundu. Tekleme kapsamı için `make calistir_kapi_kapsam`.
Aynı ARM64 konakta yalıtılmış CPU karşılaştırması açık. SMP bellek zaman
aşımını ve ölçüm geçmişi kırmızısını ayrı izle. H6 altı uygulamayı,
15 RGB karmasını ve süreç kapanışındaki fiziksel çerçeve iadesini kapsıyor.
