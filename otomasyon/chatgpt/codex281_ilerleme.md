# Dalga 281 · Dosya yöneticisi

31 Aralık, başlangıç 02.38 TSİ. Taban h0/k121 (e27680137), görev 7f7e7717a.
Seri make ve tek QEMU. Elle koşumlar sinirli.sh altında. Paralel koşum eki
gereği tam, geniş ve dayanıklılık takımları yok. Harita eklenmeden
seçici test_tumu döndürüyor. Bölümlerde doğrudan kendi kapımı koştum.

02.42 · 1 · ARM TCG masa261 tabanı 48/48. Üretim x86 1565104 bayt. İlk QEMU 38/40, Ctrl+S yokken sirala ve sirali_ilk kırmızı. Sıralama ile 40/40 ve bağımsız FAT doğrulaması geçti (26,85 sn).

02.44 · 2 · Yeni dört işlemin dördü tabanda kırmızı (EXDEV -18). Akış ve yayın sonrası silmeyle 44/44, FAT iki kopya ve FSInfo, debugfs rdump ve e2fsck -fn geçti (26,55 sn).

02.45 · 3 · 50/50 (33,40 sn). Sıfır boş blok ve salt okunur bağda hem F5 hem F6 doğru iletiyi verdi. Yazılamayan kaynak geri dönüşü, sonraki başarılı kopya, iki fsck, boş blok/inode ve salt imaj eşliği geçti. Yeni ürün değişikliği gerekmedi.

02.48 · 4 · 2.000 uzun kayıt ARM FAT sektör sınırına takıldı. 126 sektörlük kısa adlarla eski kesme 51/55, 2048 sınırı 55/55. Açılış 9740533 → 8822450 kullanıcı komutu, %9,43 kazanç. Tam koşum 41,12 sn.

02.51 · 5 · 58/58, iki PSF sayacı ve virtio Esc (39,35 sn). Farklı ELF adıyla 640×400 denemesinde PSF görünmedi. Gerçek masaustu.elf ilk açılıştan kabuğa dönüyor, ext2 bağlanınca 1280×800 oturum başlıyor. Bu ölçümler önceki çözünürlükten ayrı.

02.53 · 6 · calistir_dosya281 58/58, 8 tam çizim eşliği, 116 saat işareti. Önbelleksiz ölçüm 32,29 sn, make önbellekte 5,66 sn. Beş derlenen bozma 13 reddi tetikledi (45/58).

02.54 · Ek 2 · Harita ilk denetimindeki çift desen kaldırıldı, seçim 13 kapı. Şemsiyeler nedeniyle sınırlı listeyle devam. En pahalı salt_yaz, fat_ext_tasi, fat_ext_kopya işlemleri için açık istemde listeyi yeniden kurmayı bıraktım. 58/58 ve sekiz kare geçti, 33,18 sn.

02.57 · Ek 3 · Aynı üç hedefte istemin son satırı doğrudan okunuyor. İlk iki aday x86 ELF 1573408 bayt ile bütçeyi aştı. Ortak dosya_ciz yolunda 1569272 bayt (+4168). 58/58, 8 RGB, 32,65 sn. Köprü kart + 323 test, rc 0, 73,66 sn.

03.02 · Kapanış öncesi dosya281 58/58, 8 RGB ve hedef istemi PSF eşliği, FAT için son fsck dahil 7,74 sn. boz.py 5,60 sn, beş kod bozmasında 13 kırmızı, FAT bayt değişimi, ext2 bayt değişimi ve silinen dosya da ayrı ayrı reddedildi. Masa261, masa254, masa248, yol166 ve x86_masa100 geçti.

## Kapanış koşumları

Kökten `/home/msyrt/sinirli.sh make -j1 -f Makefile -f tests/drivers/Makefile.drivers D84_ARM_HAZIR=1` ile her hedef ayrı çağrıldı. İlk masa261 koşumunda ARM çekirdeği hazırlandı, sonraki koşumlarda aynı çekirdek kullanıldı. Ortamda `KEMGU_208_IS=1 KEMGU_HIZLANDIRICI=tcg KEMGU_ELF_ONBELLEK=1 PYTHONDONTWRITEBYTECODE=1` vardı. Süreler konak saniyesidir. Yüzdeler için yalnız konuk komutları kullanıldı.

| Hedef | Süre (sn) | Sonuç |
|---|---:|---|
| calistir_dosya281 | 7,74 | 58/58, 8 RGB, 3 PSF, FAT ve ext2 |
| dosya.py --olc, ELF önbelleği kapalı | 30,08 | 58/58, 116 işaret |
| boz.py | 5,60 | Beklenen 13 ret ve 3 içerik hatası |
| calistir_masa261 | 39,11 | 48/48, ikinci açılış |
| calistir_masa254 | 29,54 | 42/42, FAT |
| calistir_masa248 | 50,56 | 7 ölçüm, 1.000 aç-kapa, 27 bozma |
| calistir_yol166 | 0,50 | Geçti |
| calistir_x86_masa100 | 101,63 | Geçti |
| calistir_chatgpt_kopru | 73,66 | Kart ve 323 test |

Tam, geniş ve dayanıklılık takımları paralel koşum eki uyarınca koşulmadı.
`make test_secili TABAN=h0/k121` yerine seçicinin çıktısı incelendi.
İlk seçim tam takımdı. Harita düzeltmesinden sonraki 13 hedef arasında
`calistir_arm_surucu_ssh` ve `calistir_x86_surucu_seri` de var.
Bu nedenle bölüm sonlarında sınırlı kapılar doğrudan çağrıldı.
Yeni kök veya belgeler/ sayfası eklenmedi. Belge envanterinde yalnız başlık var.

03.03 · Son ölçümde 58 işin toplamı 783.740.767 → 760.024.637 → 733.779.328 komut. C281-001/002/003 masaüstünde giderildi. Derleyici kusuru gözlenmedi.

## Harita ve denetim

Harita ve işaret ettiği kaynaklar commit edildikten sonra yalnız kapanışta
`/home/msyrt/sinirli.sh python3 -B tools/sabotaj/denetle.py --yaz` ve
`/home/msyrt/sinirli.sh make -j1 uretilenler_yenile` çağrıldı.
Yüzey haritasındaki kapı sayısı 505 → 506 oldu. Sabotaj envanterine
dosya.py içindeki yedi dolaylı test dönüşümü eklendi. Araç bunların
hedef ve tekrar sayısını statik olarak çözemiyor. Geniş takım kaydı
olmadığından yaş ve kaynak farkı bilinmiyor.

| Hedef | Süre (sn) | Sonuç |
|---|---:|---|
| calistir_sabotaj158 | 3,38 | 23 test, 1.236 kayıt, 507 çözülemedi, 0 hata |
| calistir_kapi_kayit | 3,33 | 1.425 canlı satır, 1.084 farklı kapı |
| calistir_kapi178 | 6,52 | 10 test, 4 bozma |
| calistir_kapi_kapsam | 1,52 | 631/631 |
| calistir_uretilenler | 7,47 | 65 dosya güncel |
| calistir_belge_baglari | 1,81 | 163 belge |
| calistir_tarif_tasinabilir | 0,24 | 247 dosya |
| lint | 11,40 | Uyarı yok |

Kapanışta istenen 15 hedefin her biri 0 döndü. Son önbelleksiz
tekrarda 733.779.894 komut sayıldı. Üçüncü turun 733.779.328
komutuna göre 566 komutluk fark ölçüm eşiğinin altında.

03.04 · git diff --check h0/k121 temiz. 7f7e7717a sonrasındaki 14 dosya izinli kapsamda. Görev metni aynı, üretilen iki tablo ayrı tutuldu.
