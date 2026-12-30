# Dalga 271 · İlerleme

Başlangıç 00.03 TSİ, h0/k121 (0cb08bb52), görev d6d57126c.
Komutlar /home/msyrt/sinirli.sh altında, make -j1, TCG, tek konuk.
Son paralel koşum eki nedeniyle bölümde kendi kapısı, seçicide yalnız önizleme.

1. 00.09 · Önce kabuk259 iki konukta 40/40. Ardından
   `python3 -B tests/arac271/kos.py --olc` (hazır PC çekirdeğiyle --pc)
   14,67 sn. İki tarafta 30/30 mevcut davranış, FAT 15/15. Kapalı uç
   ARM'de -113, PC'de -111. Dört kullanım sorunu, DNS ve HTTP
   açıklamaları ikinci bölümde ele alınacak. İlk FAT sorgum küçük harfli
   dizin istedi, imaj yazıcısının kısa adı VERI. Parçalı gövde için
   varsayılan akış ve 1 MiB + 18 denemesi ARM'de -12 verdi.
   `python3 -B tests/arac271/boz.py` gövdeyi ters çevirince duz.txt,
   Range beklentisini bir artırınca /kalan reddedildi.
2. 00.11 · İki kez 30/30, 23,35 sn. Eski beklenti DNS önerisini reddetti.
   Üç sessiz sunucu hatası açıklandı. İki mimaride aynı kapalı uç tanısı.
   Ad çözme, port, CGI, URL kodu, bağlantı, HTTP durum, boyut, bozuk yanıt
   ve döngü için dokuz ayrı derlenmiş bozma beklenen satırda kırmızı.
   İlk ikiyle toplam 11/11. C271-001 uygulandı.
3. 00.13 · --ilerleme iki istek için iki hedefi, akış sayacı 1048576
   baytı gösterdi. Ctrl+C ön planda 143, komut satırında 130. Eski
   alti.txt korundu. İki konuk 29,83 sn, 30/30 ve FAT 17/17. Başlangıç
   yazısını derlemede, sayacı ve iki çıkış kodunu beklentide bozma 4/4 kırmızı.
4. 00.13 · QMP set_link kapalıyken 35 konuk tıkı. Gövdenin kalanını
   15. tıktan sonra verdim, 20 tık boyunca bitiş gelmedi. Yeniden açınca
   hem aynı indirme hem yeni GET geçti. 20,22 sn, iki FAT 19/19.
   Bağlantıyı açık bırakma erken tamamlamada, sonraki gövdeyi ters
   gönderme FAT okumada reddedildi. Haritasız seçici test_tumu istedi,
   çalıştırılmadı.
5. 00.17 · ARM64 ve x86_64 ileti ve kod eşliği 30/30, 23,58 sn.
   İki tarafta önce ve sonra sunucu 200, 404 ve Ctrl+C. İlk ARM
   son açılışı sessiz başarısızdı, tanı eklenince -105 ölçüldü.
   Yalnız döngüyü kaldırmak bir koşuda sessiz kaldı. İlk soket
   sonucunu -105 yapınca 7,00 sn içinde başarı, yeniden denemeyi
   de kapatınca kırmızı. Yalnız PC DNS kaydı ve sunulan gövde
   ayrı ayrı bozulunca doğru yerde ret. C271-002 açık, C271-003
   uygulandı.
6. 00.19 · calistir_arac271, boş ELF önbelleğiyle 40,52 sn (8 derleme),
   hazır ELF ile 22,73 sn. Süre iki çekirdeğin hazırlanmasından sonra
   başlıyor. İki derleme işçisi, tek QEMU. 31 senaryo bekleten değişiklik
   AssertionError 30, make rc=2. Geri alındı. Sayaç pozitifliği de aranıyor.
   Harita denetimleri bu commit'ten sonra.
   Kayıt kapısı ilk denemede 05-uygulama ile yinelenen indir.kem
   desenini reddetti. Ek eşlemeyi indir*.kem olarak ayırdım.
7. 00.21 · Kayıt 1386 satır, 1075 kapı, kapi178 ve kapsam 631/631 geçti.
   İkinci tur 31,68 sn. En pahalı üç işte toplam komut sayısı ARM64'te
   201629 → 192619, PC'de 221982 → 211192. İki sabit alan adının
   ayraç ve harf kontrollerini bozma 11/13/14/15 ile reddedildi.
   Başta iki ret daha sonraki/önceki örnekteydi (17 ve 12). Karma
   harfli örnek ve ayraç sırasıyla beklenen denetimler ayrıldı.
8. 00.28 · Üçüncü tur 31,98 sn, iki tarafta 30/30 ve 19 dosya.
   ARM64 düz GET 18321 → 15638. Yeni HTTP ile eski seçenek ayrımı
   ayrı ölçülünce 16947. Sürüm, eski sürüm, şema ve izin bozmaları
   19/20/23/25 ile reddedildi. Ardından ayrı --sayfa isteğini ekleyince
   ARM'de kablo sonrası yeni GET yerel eşe gelmedi. Tanı koşusu
   -105'i gösterdi. Bu ek senaryo sonraki düzeltmeyle kaydedilecek.
9. 00.30 · --sayfa tam çıktısı ve dosya indirme tamponu düzeltmesiyle
   calistir_arac271 33,20 sn (Python konuk koşucusu). C271-003
   istemciye de uygulandı. İlk çağrıda -105 zorlanınca 15,95 sn'de geçti,
   koşulu -104 yapınca reddedildi. Yanlış sayfa adresi de kırmızı.
   Eş kabul tavanı 5 saniyelik konuk bütçesi ve yük için 10 saniye.
10. 00.36 · Ürün kapılarından http249 49 sn ve ag236 33 sn geçti.
    İlkinde 100000 girdide fark yok, tek taraflı kapanış bozması
    4307 fark, 31 derlenmiş ret. İkincide 15 ret. Karşılaştırma
    ve turlar bulgu belgesinde. Kılavuzun envanter satırı Dalga 85'te.
    Yeni belgeler/ yolu açılmadığından 271 envanteri yalnız başlık.
11. 00.37 · Ön denetim --ilerleme seçeneğini kılavuzun komut
    tablosunda bulamadı. Tablo da örneğe uyarlandı. belge_baglari
    163 belgeyle yeşil, tarif_tasinabilir 238 dosya. Üretici beş
    eski kılavuz ve harita çıktısı, sabotaj158 kendi envanterini
    bildirdi. Bunlar son adımda kendi araçlarıyla yenilenecek.
12. 00.41 · python3 -B -u tests/arac271/kos.py --uzun --olc
    63,00 sn, rc=0. İki gerçek zaman aşımı, aynı -110, eski içerik,
    yeni 128 bayt, SSH yardımı ve bozuk Location ile FAT 20/20.
    ARM64 979 ve 976, PC 1004 ve 1006 tık. Uzun koşu elle çağrılıyor.
    Kısa kapıdan bağımsız. Yardım verileri hâlâ eski olduğundan ilk
    calistir_kilavuz beklendiği gibi kılavuz uyuşmazlığında durdu.
13. 00.42 · Toplu bozma koşusu 13 retten sonra durdu. Sunucu
    senaryosu da 143 beklediğinden eski kesme kalıbı iki yerdeydi.
    Kalıp indir ile sınırlandı. Komut satırı iptalinde beklenen ret
    ayrıca adlandırıldı. 26/26 kalıp tekil. Geçici kopyaya ikinci
    eşleşmeyi koyunca ilk konuktan önce rc=1. Düzeltilmiş koşuda
    indir çıkışını 130 beklemek doğru yerde reddedildi.
