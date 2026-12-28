# Dalga 121 ilerlemesi

Taban 88c401bf. Çalışma ağacında 15.23 TRT başlangıç, 28 Aralık 2026.
Ölçümler ARM64, clang 18, hızlı çekirdek, 2 GiB systemd kapsamı.
Tam takım ve QEMU çalıştırılmadı. Seçici her bölümde önce salt okunur
çalıştırıldı. test_tumu seçen test_secili paralel koşum kuralı gereği yürütülmedi.

## A · 15.37

- A1, A1–2, A1–3, A1–4 için ayrı kurulum, IR2=IR3. Her birinde
  3.531 .kem dosyasında rc, stdout ve stderr eşit. T008 9, G006 37, L002 73.
- deney121.py her sürümde 5 ASan senaryosu, 6 ölçüm, 7 AB/BA çifti.
  Sıfır, tek, taşma, büyüme, eş ad ve dört panik. Sonuçlar A1–A4 notlarında.
- Tek taraflı IR bozma. Temizlemede < yerine <=, toplamda çıkarma,
  kazanç ve karede toplama. Dördünde de rc 0, değer kâhini kırmızı.
- Köprü kart + 322 test geçti. Ek dalga 99 ile 324 OK, atlama yok.

## B · 15.41

- B tek başına iki kuşak 8.855.493 bayt. 3.531 denetim eşit.
- İlk kısa ölçüde kullanıcı süresi sıfıra yuvarlandı. Sekizli demetle
  yeniden ölçüldü. PGM'nin 81.935 baytı kâhinle birebir aynı.
- ASan iki tarafta alan, göze, kapanış ve 5 sınır örneğini geçti.
  Eski metni boş verince 32.771 yerine 4 bayt, kâhin kırmızı.
- Seçici tam takıma düştü. Paralel koşum istisnası uygulandı.

## C6 · 15.46

- hazir121.py yedi girdiyi yeniden üretti, bayt farkı yok. C6 tek başına
  iki kuşak 8.831.879 bayt, 3.531 denetim eşit, ASan 5/5.
- Ek kapasiteyi kaldıran karşı deney tabandır. Ayrı modül tekrar 90.000 KiB
  üstünde, yama ile yedi koşunun en yükseği 89.760 KiB. Eşik değiştirilmedi.
- A1'in sabit üst sınırını işaretli tam32 aralığıyla sınırladım.
  B yamasındaki boş bağlam satırını temizledim. Birleşik kopyada yeniden sınanacak.
