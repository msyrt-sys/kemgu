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
