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

## C7 · 15.53

- Sayaçta --check 4.931, --llvm 9.135 örnek. İlk on ve geometrik boyutlar
  bulgularda. C121-001 ve C121-002 için küçük girdiler eklendi.
- C7 tek başına IR2=IR3 8.833.127 bayt, 3.531 denetim eşit, ASan 5/5.
  Yedi çiftte en iyi ortanca düşüş %4,82. Eşik korunarak elendi.
- Denetim aracında rc=0 olan iki yapay sonuçtan birine tek satır ekledim.
  Bir fark bildirildi, araç 1 döndürdü. Seçici yine tam takımı seçti.

## D · 15.56

- ir121.py ve boy121.py dört gerçek birimi ölçtü. Kabuk en büyük örnek
  olduğu için ARM OS ve dil örneği de eklendi. Her iki tarafta opt doğruladı.
- Üç büyük birimde clang -O0 ile altı nesne üretildi. İkinci koşuda da
  llvm-size text boyları aynı. D.kem ASan altında 42 verdi, sınır 5/5.
- Ayıklama kuyruğunu boş bırakan karşı deneyde 35.929 bayt değişmedi ve
  oku_le64 kaldı. Denetim reddetti. Aynı generic gövdeyi iki kez verince
  sayaç bir tekrar saptadı. Seçici tam takımı seçti, çalıştırılmadı.
