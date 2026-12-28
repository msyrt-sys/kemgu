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
