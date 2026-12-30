# Dalga 228 ilerlemesi

Taban e8e6b8111, görev 98905428f. 30 Aralık 2026, İstanbul. Başlangıç 10.56.
Son paralel koşum eki gereği tam, geniş ve dayanıklılık takımları kapalı.
Seçim önce çalıştırmasız okunur. Üretilmiş dosyalar sonda tek commit alır.

1. 11.00 · Kesirli yoğun matrisler ve işçi yolu. 50 örnek geçti.
   Vektör toplamını çıkarma, küçük pivot, kök yerine köşegen ve bölme
   yerine çarpma ayrı ayrı derlendi, dördünde de kâhin kırmızı.
   Belge aracı sadece test_<modül>.kem çağrılarını tanıyor. Mevcut
   test_matris.kem değiştirilemediği için yeni kesirli matris ailesi
   seyrek modülünde. Tamsayı ailesi değişmedi.
   Bölüm kapısı geçti. Seçili takım altın çıktıda 5 yeni kayıtla durdu.

2. 11.02 · Doğrudan DFT ile iki yönde ve gerçek girdide 58 sınama.
   Sanal sıfıra bir ekleme ve Bluestein kuyruğu işaretini tersleme kırmızı.
   Bölüm kapısı geçti. Seçili takım altın çıktıda 10 yeni kayıtla durdu.

3. Görüntü 65 ve ses 81 girdi. Sobel y, kutu yuvarlama, sütun, kırmızı
   ağırlığı, toplam işareti, Q15 böleni ve ara değer bozmalarının yedisi kırmızı.
   Bölüm kapısı geçti. Seçili takım altın çıktıda 20 yeni kayıtla durdu.

4. 11.06 · Python int ile 374 sınama. Okuma tabanı, ASCII çıkışı,
   toplam işareti, Karatsuba üst terimi ve bölüm bozmaları kırmızı.
   Üst terimi silince iç içe çarpımda çıkarma önkoşulu bozulup panik
   verdi. Aynı bozmanın tek düzeydeki 576 basamaklı örneği yanlış
   sonuçla yakalandı. Temiz koşumda her iki derinlik de denetleniyor.
   Bölüm kapısı geçti. Seçili takım altın çıktıda 25 yeni kayıtla durdu.

5. 11.07 · 58 ek CSR girdisi, iki birikimde işaret bozması kırmızı.
   Yoğun Python çarpımı boş satırları ve sıfır iç boyutunu da denetler.
   Bölüm kapısı geçti. Seçili takım altın çıktıda 25 yeni kayıtla durdu.

6. 11.10 · 686 kâhin girdisi, 20 işlev, 5 çalışan belge örneği.
   NumPy ile kıyas girdileri, yoğun işlemlerde GCC ve OpenBLAS. CPU 18,19.
   Yedi süreçte en kısa seri süreye göre ilk üç blok çarpım 864715 ns,
   Cholesky 693049 ns ve 4093 çift karmaşık FFT 593576 ns. Aynı FFT
   çekirdeğini kullanan gerçek giriş 579176 ns. İlk ölçüm bu commit'te
   tests/hesap228/kiyas.py ile tekrarlanabilir.
   Bölüm kapısı geçti. Seçili takım altın çıktıda 25 yeni kayıtla durdu.

7. 11.11 · İkinci tur. İki satırla sağ şerit paylaşımı 730169 ns,
   Cholesky'de alt üçgen ve geçici üst satır 246707 ns, Horner ile
   karmaşık 4093 FFT 475750 ns. Üçünde de %3 eşiği aşıldı.
   Bölüm kapısı geçti. Seçili takım altın çıktıda 25 yeni kayıtla durdu.

8. 11.14 · Üçüncü tur. Dört satır 720378 ns, açık vektör 258916 ns,
   simetrik faz 502983 ns. Hiçbiri ikinci turu %3 geçmedi, üçü de geri
   alındı. 384 boyda iki sistemli LU, Cholesky ve çözme hızlandı.
   256 ek bölüm sınamasıyla 942 girdi. --boz 20/20 kırmızı. DFT en
   büyük mutlak bileşen farkı 6,43041e-13. Kayıt 1139 satır geçti.
