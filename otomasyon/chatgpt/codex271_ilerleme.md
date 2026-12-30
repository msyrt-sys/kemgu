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
14. 00.44 · Son bozma koşusu 103,27 saniyede rc=0. Beklenen
    yerde 24 ret ve iki geçici -105 kabulü. Sayaç 0 iken adres,
    süre alt sınırı 2000 tık iken ilk bekleme (973 tık) reddedildi.
    Kısa kapıda ayrıca sağlam HTTP örneği ve sekiz derlenmiş ret.
    Dalga 271 kaynağı kaydedildikten sonra
    `python3 -B tools/sabotaj/denetle.py --yaz` ve
    `make -j1 uretilenler_yenile` birer kez çalıştı.
    Kılavuzdan üretilen boot/kabuk_yardim.dat, boot/kilavuz.dat,
    test/ornekler/kem_os_kilavuz_indeks.kem ve belgeler/kullanici/komutlar.md
    ile yüzey haritası (496 → 497) ve 158 envanteri ayrı üretim commit'inde.

## Kapanış

`unset PYTHONPATH` ardından KEMGU_HIZLANDIRICI=tcg, KEMGU_208_IS=1,
KEMGU_ELF_ONBELLEK=1, PYTHONDONTWRITEBYTECODE=1. Kök hedefleri için
`/home/msyrt/sinirli.sh make -j1`, sürücü kapıları için ayrıca
`-f Makefile -f tests/drivers/Makefile.drivers`. Hazır ARM çekirdeği
kullanıldığında D84_ARM_HAZIR=1. Bir seferde tek QEMU. Süreler duvar
saatiyle ve tam saniyeye yuvarlanmış. Kapıların tamamı bulundu.

| Kapı | rc | sn | Sonuç |
|---|---:|---:|---|
| calistir_arac271 | 0 | 25 | Hazır çekirdeklerle 30/30, iki FAT 19/19 |
| calistir_arac271 | 0 | 79 | Son üretim sonrası çekirdek hazırlığı dahil. Konuk koşucusu 20,45 sn |
| calistir_http249 | 0 | 49 | 100000 girdi, 31 bozma |
| calistir_ag236 | 0 | 33 | 15 bozma |
| calistir_kabuk259 | 0 | 17 | İki kez 40/40, A ve NXDOMAIN, betik 8/8, arama 15, tuş 25 ve 26 |
| calistir_kem_os_arm_ag | 0 | 354 | Ağ, kabuk, masaüstü ve 123 ARM56 örneği |
| calistir_chatgpt_kopru | 0 | 70 | Kart ve 323 test |
| calistir_sabotaj158 | 0 | 2 | 23 sınama, 1199 kayıt, 470 çözülemeyen, 0 hata |
| calistir_kapi_kayit | 0 | 3 | 1386 canlı satır, 1075 kapı |
| calistir_kapi178 | 0 | 4 | 10 sınama, 4 bozma |
| calistir_kapi_kapsam | 0 | 2 | 631/631 |
| calistir_uretilenler | 0 | 7 | 65 güncel, 0 yenileme |
| calistir_belge_baglari | 0 | 1 | 163 belge |
| calistir_tarif_tasinabilir | 0 | <1 | 238 dosya |
| lint | 0 | 10 | Uyarı ve atlama yok |
| calistir_arac271 | 0 | 24 | Son hazır çekirdek koşusu 20,58 sn, atlama yok |
| calistir_kilavuz | 0 | 97 | Yenilemeden sonra 30 konu ve 36 QEMU komutu doğrulandı |

Çekirdek hazırlayan iki çağrının her birinde dört KEM-OS OK geldi.
RAM en çok 1 GiB olan bu dört açılışta üst bellek alt deneyi atlandı.
Diğer dört "atlandi" eşleşmesi başarılı örneğin kendi sayacıydı.
Geniş koşum kaydı yok uyarısı sabotaj158 yerleşim ve yaş denetimine
ait. Dört yeni dolaylı değiştirme çağrısı envanterde aday olarak kaldı.
Bunların kaynak eşleşmeleri ve sonuçları boz.py ile ayrıca denetlendi.

C271-001 ve C271-003 uygulandı. C271-002 açık. SSH kapsamı hedef,
port ve yardım. Dış sisteme veya gerçek diske erişim yok. Yeni derleyici
kusuru saptanmadı. Son seçici önizlemesinde `boot/*` kuralı üretilen
iki yardım dosyası yüzünden test_tumu seçti. Son paralel koşum ekine
uyarak test_secili, tam, geniş ve dayanıklılık takımları çalıştırılmadı.

Görev commit'ine göre 25 yol kapsamda. Kılavuzun üretilen dört
türevi KAPSAM'daki üretilen haritalar içinde sayıldı. Kaynakları
yalnız kılavuz ve mevcut üreticiler. `git diff --check h0/k121`
temiz. Görev dosyası ve dal adı aynı. Birleştirme, rebase, push ve PR yok.

00.48 TSİ, toplam yaklaşık 45 dakika. Görevin 13 kapısı, köprü
ve ek kılavuz kapısı yeşil.
