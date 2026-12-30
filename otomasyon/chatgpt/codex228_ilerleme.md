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
   Bölüm kapısı geçti. Seçili takım altın çıktıda 25 yeni kayıtla durdu.

## Teslim denetimi

Her bölümde `make -j1 test_secili TABAN=e8e6b8111` ve
`make -j1 -f Makefile -f tests/drivers/mk/228-hesap.mk calistir_hesap228`
çalıştı. Ara koşumların altın farkları yalnız yeni girdilerdi.
Son aşamada `python3 -B tests/hesap228/belge.py --yaz`,
`python3 -B tools/sabotaj/denetle.py --yaz`, `make -j1 uretilenler_yenile`
ve `python3 -B tools/altin/cikti.py --derleyici build/codegen --isci 2 --yenile`
kullanıldı. Çağrı aracı önceki 14 eksik çağrıyı, 5 eski maliyeti ve
20 yeni işlevi işledi. Satır eşlemenin geri çağrı maliyeti sözleşmede
O parantezi içine alındı. Yeni belge dizindeki mevcut kılavuzlara
eklendiğinden envanterde yeni bir sayfa yok.

| Kapı | Gözlem |
|---|---|
| calistir_hesap228 | 942 girdi ve 5 örnek geçti, 20 ayrı bozma yakalandı |
| calistir_stdlib_check, calistir_stdlib_ithal | Geçti, 37/37 modül, muafiyet yok |
| calistir_altin_cikti | 25 yeni satır, 4624 satırda fark yok |
| calistir_altin_sonuc | 4086 satır ve 12 bozma geçti, x86 QEMU işlemleri kilitle seri |
| calistir_sabotaj158 | 23 sınama, 1056 kayıt, 329 statik çözümsüz, 0 hata |
| calistir_kapi_kayit | 1139 canlı satır ve 1035 kapı |
| calistir_kapi178 | 10 test ve dört bozma geçti |
| calistir_kapi_kapsam | 631/631 |
| calistir_uretilenler | 65 güncel, son denetimde sıfır yenileme |
| calistir_belge_baglari | 159 belge geçti |
| calistir_tarif_tasinabilir | 198 dosya geçti |
| calistir_belge154 | rc 2, C228-001. Dizin dışında hata bildirilmedi, 26 bozma ayrıca geçti |
| lint | rc 2, C228-002. -k ile başka hata yok. Tarifin kendi 10 komutu ayrı ayrı geçti |
| calistir_chatgpt_kopru | rc 2, C228-003. 171 testten sonra UTF-8 çıkış 139. Kalan 151 test ayrıca geçti |

Sürücü hedeflerinde kökle birlikte 154-belge.mk, 178-kapi.mk,
lint için tests/drivers/Makefile.drivers yüklendi. Geniş koşum kaydı
bulunmadığı için sabotaj yaş ve yerleşimi doğrulanamadı. Bu dalgada
geniş takım çalıştırılmadı. Beş içe aktarmalı örnek ayrıca dogrula.sh
ile geçti. Aynı 942 girdi Clang -O0 ve --tahliye-yok ile de eşleşti.
Belge 220'nin kitaplık denetimi 52 kaynağı derledi, 451 çağrı bağlantısı
ve 13 şablon çağrısı geçti. [Ölçüm ve kalanlar](../../docs/drivers/codex228_bulgular.md).

Tablolar yenilendikten sonra son seçili koşum 16 hedef seçti. Altın
kapıları, belge bağlantıları, 9/9 kaçış kolu, QEMU BELGE15 (8 kaynak,
178 komut) ve 17982 programlık bozma taraması (liste dışı sapma yok)
geçti. Seçili koşum C228-003 nedeniyle köprüde rc 2 ile durdu. Konak
şemsiyesinin tamamı çalışmadı. Hesap kapısı dahil teslim kapıları
ayrıca çalıştı. Senaryo 167 geçti. Üretim denetimi rapordaki bağımsız
.kem örneğinin tüketicisi olmadığını saptadı. Aynı on satırı yama
notundaki yeniden üretim komutuna taşıdım. Ardından kapı seçici,
üretim ve kitap (156 koşum, 72 ret, 0 parça) geçti.

11.26 · Yaklaşık 30 dakika. Üç açık kapı için
[C228-001–003](../../docs/drivers/codex228_yamalar/README.md).
Görev dosyası ve yasak yollar değişmedi. Ağ erişimi, dal değişimi,
birleştirme, rebase, push veya PR yapılmadı.
