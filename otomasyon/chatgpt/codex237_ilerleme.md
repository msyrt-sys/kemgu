# Dalga 237 ilerleme kaydı

Başlangıç 30 Aralık 14.32 TSİ. Dalın ilk commit’i 983d47997, kitaplık tabanı 10cf87887. Her seçimden önce `python3 -B tools/kapi/kapi_secici.py --taban 983d47997` ile hedefleri denetledim. Seçim yalnız tam takım olduğunda paralel koşum eki gereği o takımı başlatmadım.

1. 14.33 · Dalga 232 son ölçümünde 90 satırdan 37’si C/son < %103. 14 ayrı işte 14 ayırma, 12 dönüşüm, 8 arama, 3 genel eşitlik satırı. Sıralamayı ham tablodan çıkardım. Seçici yalnız tam takım döndürdü.
2. 14.36 · Ayırma. Önceden hesaplanan boy 256 KiB ve üstündeyse, en az 16 ve ikinin kuvveti kadar tekrarda ara bayt dizisi kalktı. 32 KiB × 16 için 14272 → 12544 ns. ×8, ×12 ve ×20’de genel dörtlü katlama kaybettiği için bu şekiller eski yolda kaldı. Kısa listede öğe iki eklemeden önce alınıyor. 64 baytta 67,75 → 61,66 ns, 32 KiB’ta 1096 → 1144 ns. Üç boy, CPU 18, 18 süreç. Kümede 512’ye kadar yer ayırma ve tabloda başlığı sıfırlama sonrasına alma %3’ü geçmedi. İkisini de geri aldım. Kit232 geçti. Yeni eşlikte büyük katlamayı yarıya indirme ve liste öğesini boş verme kırmızı. Seçim yalnız tam takım.
