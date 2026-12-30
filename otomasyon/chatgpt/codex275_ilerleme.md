# Dalga 275 · Yerel ilerleme

31 Aralık 2026, İstanbul. Dal codex/dalga275, ortak taban fcaaea2be,
görev eacea3122. Paralel koşum ekindeki kısa kapılar kullanılıyor.
Elde başlatılan deneyler /home/msyrt/sinirli.sh altında.

1. 01.21–01.24 · python3 -IB tests/lsp275/kapi.py geçti. İlk koşum
   DT-SOZ-003#2 için bağlantı sayısında durdu. Kurulu VSIX ile 264 ilk
   ileti ve yer, 17 bildirim, 12 yardım geçti. Bağlantıyı kaldırma,
   bayt sütunu, yardımı kesme ve sıfır konum ayrı ayrı kırmızı.

2. 01.24–01.26 · Aynı komutta sekiz yazım, iki bildirim düzeltmesi
   uygulandı ve tanılar temizlendi. Beş olumsuz örnek geçti. İlk sürüm
   bozması sessizdi, testte metin de değiştiğinden ayrı bir koruma
   çalışıyordu. Yalnız sürümü ilerletince yedi yeni bozma kırmızı.
   fcaaea2be ile seçici önizlemesi calistir_surucu_konak üzerinden
   43 ayrı mk dosyasının deneylerini de çekiyor. Paralel ek gereği
   bölüm kapılarıyla sınırlı kalındı.

3. 01.26–01.28 · Seçmeli aktarımda ilk kapı başvuru kümesinde durdu.
   Dört açık dosyada üç başlangıç konumu, bildirim dahil ve hariç,
   aynı dört düzenleme, uygulama sonrası üç temiz yayın geçti.
   Seçmeli tanım, başvuru, adlandırma, dönem ve çakışma bozmaları
   beklenen iddialarda durdu. Önceki 11 bozma da kırmızı.

4. 01.28–01.29 · taskset -c 8 python3 -IB tests/lsp275/olcum.py
   iki sunucuda beşer tekrar geçti. 50.000 satırda kurulu katmanın
   tek tuşu 54,938 ms, geri alma 57,875 ms, gözlenen en yüksek RSS
   toplamı 190,7 MiB. Belleği sıfır döndüren ve hatalı tuş yerine
   geçerli harfi yazan iki ayrı geçici kopya kırmızı.

5. 01.29 · python3 -IB tests/lsp275/yarim.py geçti. 260 öneğin
   251'inde tanı var. 780 sorgu ve ayrıca 520 kesintisiz geri silme
   ve yazma adımı geçti. Harfi boşlukla değiştirme tam metin
   eşliğinde, son ayracı silme toparlanmada kırmızı.

6. 01.30 · make -j2 -f Makefile -f tests/drivers/Makefile.drivers
   calistir_lsp275 ilk koşum 9,453 sn. 16 ayrı çalışan istemci
   bozması beklenen iddiayı düşürdü. Süre sınırı 60 sn.

Ek tur 2 · 01.32 · taskset -c 8 python3 -IB tests/lsp275/ek.py
ile 500 çağrıda tanım, başvuru ve adlandırma istekleri en az
3/504/504 → 2/3/3. Süreler 3,499/416,755/400,570 ms'den
3,966/9,622/6,115 ms'ye geldi. Tanım süresinde kazanç yok.
İşlev değerini de kapsayan beş konumda gölgelenen parametre ve
çağrısı korunuyor. Gölge çözümünü kapatma kırmızı.

Ek tur 3 · 01.33 · Aynı üç sorguda 1/2/2 istek ve en az
2,070/7,535/5,412 ms. Belge sürümü değiştikçe tüketicinin dizini
yenilendi. 40 çağrılı kısa denemede istek sayısı denetleniyor.
Simge önbelleğini ve iki gereksiz sorgu korumasını ayrı kaldırınca
üçü de kırmızı. Toplam 20 istemci bozması yakalandı.
