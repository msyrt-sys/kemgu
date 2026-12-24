# Dalga 83

## A — Envanter

- Taban h1/csiz (6af24338), görev 98b05fb7. ARM64, cmp build/kemgu build/codegen çıkışı 0. Yerel süre sütunu toplamı 12.318,279 sn. Bu değer CPU ölçümü değildir.
- `python3 -B tools/kapi/kapsam_listesi.py --envanter` ile kök ve sürücü Make veritabanında 505 farklı hedef, 620 çağrı kalıbı, 1.240 derleyici geçişi. TSV ikizleri ortak hedef adıyla gösterir. Sayım birimi betiğin bir derleyiciye ait girişi. İç QEMU açılış sayıları buna dahil değil. 16 şemsiyenin senaryo, aygıt, RAM ve turları ayrıca iki tabanda 504 kayıt.
- Ayrı tutulacak girdiler kesinti80 tohum 80 ve 81, dalga41 kurulu kesinti 410600 ve 410650, ARM hazır imaj ve ayrı bağlama yolu. Derleyici dışında kalan --tahliye, optimizasyon, profil, mimari, kip, yeniden açılış ve kalıcı disk sınamaları korunacak.
- `make test_secili TABAN=h1/csiz` beş hedef, rc 2. Kapsam, kayıt (281), belge ve seçici geçti, atlama yok. belge15 iki turda da eski kılavuz örneğinin bağlama komutu eksik olduğu için durdu. fsck_qmp komutu ve bağlama öncesi/sonrası bayt denetimi eklendi. Kılavuz 200 örnek, 520 satır ve 161 kâhin geçti. QEMU tekrarı B'de.

## B — Tek derleyici

- Envantere ardışık tarif ve dolaylı çağrılar da eklendi. Son taban 510 hedef adına ait 631 satır. 625 özdeş çift ve altı ayrı girdi ile 1.256 girişten 631'e geçildi. Birim make çağrısının derleyici başına girişidir. Betik içindeki tüm açılış ve döngülerin sayısı bu toplamdan çıkarılamaz.
- Tam olarak ayrıştırılan 16 şemsiyede eski 312 ve 192 kayıt yeni 156 ve 96 kaydın ikişer kopyası. Derleyici adı normalleştirilip çokluklar karşılaştırıldı, fark yok. Diğer hedeflerde tarifin betik, argüman ve ortam girdileri karşılaştırıldı. 80/81 ve 410600/410650 tohumları ile hazır/ayrı ARM imajları teklenmedi. Ölçekli TCP kipini geçici Makefile'da bozunca denetim eksik ve fazla girdiyi buldu, rc 1.
- Sarmalayıcı listeleri ve süreç kâhini derleyici ortamı kaldırıldı. Değiştirilmiş derleyici ve başlangıç nesnesiyle önbellek anahtarı sınayan doğrudan parametreler korundu. Eski ikizlerin süre/bellek satırlarında codegen örneği esas alındı. Yeni süre ölçümü teslimde.
- Kayıt (258), kapsam, seçici, bütçe, üretilen 60 dosya, paylaşım ve taşınabilirlik geçti. Koşucu birim sınaması 55, skipped=1 (ShellCheck yok). Dalga 33–36 envanterleri geçti. Sürücü lint eski Dalga 43 kapsam kuralında durdu, 44 de aynı neden ile reddetti. Bu iki denetleyici tools/codex altında, değiştirilmedi. Görev 83 kapsam denetiminde kendi farkımız temiz.
- Beş bağımsız mutasyonun her biri AssertionError ile make rc 2 verdi. Süreçte negatif boş çerçeve, UDP'de iki ICMP, diskte iki geçici hata, masaüstünde DosyalarX, istisnada HLT=2 beklendi. Özgün beklentiler geri kondu ve beşi geçti. Diskte bir eşzamanlı deneme S5 zaman aşımı verdi, sonraki koşum 6/6. fsck bağlama BPB ve günlüğü değiştiriyor. FAT ve veriyi karşılaştırıp ikinci fsck ile üç yetim kümenin korunduğunu doğruladım. BELGE15 altı kaynak, 178 komut geçti.
- `make test_secili TABAN=f96d5a45` seçicisi kök Makefile nedeniyle test_tumu istedi. Tek takım kuralı gereği tam koşum teslim aşamasına bırakıldı. Geçici MAKE sarmalayıcısı açık eşlemelerin birleşimindeki 39 hedefi çalıştırdı, rc 0. 5 düşük RAM üst bellek iletisi ve yukarıdaki unittest atlaması görüldü. ARM token ve LLVM 311,83 sn. Kesinti 80 ve 81 için yayından önce/sonra 3/7 ve 4/6.
- Süreç kâhini ortamı kaldırılınca eşlenen sekiz ek hedef ayrı çalıştırıldı, rc 0. 50 ve 150 tekrarda süreç heap artışı 0, kabuk 3.083.136 baytta kaldı. Son ek denetimlerde ARM süreç TCG GICv2/v3 ve KVM GICv3, istisna, gezgin ve Dalga 64 birim sınamaları (12/12) geçti. [Süre raporu](codex83_sure.md).

## C — H6

- [Altı uygulama ve pencere yönetimi](codex83_masaustu.md) için önceden piksel kâhini vardı. Yeni uygulama ve kapı eklenmedi. Kök takımın temel kapısında 15 SHA-256 ve doğrudan RGB karşılaştırması, fiziksel çerçeve haritası ve canlı kullanıcı belleği denetlendi. 28,52 sn, rc 0.
- Dalga 42 dosyalar, belgeler, erişim ve Dalga 43 görev kapıları rc 0. Sonlandırma sonrası 43.680 → 40.086 → 43.680 boş çerçeve. B'deki PXE günlüğünde QEMU kapsamı dışında kalan dört fiziksel donanım kuralı var, eksik veya yasak satır yok.
- `make test_secili TABAN=b25b8400` beş hedef rc 0, ATLANDI yok. Belge, BELGE15, temel, 32 örnek kısa dayanım ve PXE geçti. 50 geçiş 114,4 sn, 10 adımda USB ve seri aynı.

## Son tam takım

23 Aralık 2026. 9ec4d33e üzerinde fetch ve `git merge origin/main` yapıldığında
42258e98 zaten ataydı. Dokuz geçici dizin ve dört Python önbelleği temizlendi.
`make -k -j10 --output-sync=target test_tumu_olcum` bir kez çalıştı.
Kilit ve başlangıç 23.00.20, bitiş 23.46.40 TSİ. Zaman raporu 46 dk 17 sn,
rc 2. Dalga 82'nin 41 dk 37 sn sonucundan 4 dk 40 sn uzun. CPU ve ilk on
kapı [süre raporunda](codex83_sure.md). İzole karşılaştırma OLCULEMEDI.

- 259 sınıflı hedefin 15'i tarifi olmayan şemsiye. 244 tarifli hedefin tamamı ve dokuz alt make kapısı ölçüldü. 253 farklı kapıda 252 sıfır, bir hata. 35 süre bütçesi uyarısı. Kapsam ve bütçe denetleyicisinin kendi testleri geçti.
- SMP bellek 150 sn zaman aşımı. Disk başlangıcı 0, sonu 1 tanı dizini (build/smp.4pj7og). Süre özeti ayrıca üç kapıda ölçülemeyen değerler bildirdi, ikisinin 12 takımlık geçmişi kırmızı. [Bulgular](codex83_bulgular.md).
- 12 ATLANDI satırı içinde beş düşük RAM iletisi, altı artımlı derleme sayacı ve bir Lean açıklaması var. Bir unittest atlandı (ShellCheck). H6 temel 41,24 sn, çerçeve ve kullanıcı belleği başlangıca döndü.
- Takım sürerken #524 birleşti. İkinci fetch ve merge (9bc874b6) sırasında tek çakışma fsck_qmp.py oldu. Tam takımda doğrulanan FAT ve veri denetimi korundu. Ana daldan gelen tools/altin/sonuc.py olduğu gibi alındı. Görev commit'i değişmedi. İkinci tam takım çalıştırılmadı.
- Ayrı `make calistir_bm_x86_smp_bellek` rc 0, 362,27 sn (derleme ve ikinci süreç deneyi dahil). Dört kez 10.000 ver/iade, 47.697 boş çerçeve ve bit haritası değişmedi. İkinci sınama 50 tekrar, süreç heap +0. Tam takımın rc 2 kaydı korundu. Tanı dizini build/d83 altına alındı.
- Birleşme sonrası `_calistir_fsck_qmp` rc 0 ve `make test_secili TABAN=9ec4d33e` dört hedef rc 0. İki altın sonuç kapısı, belge ve BELGE15 geçti. Ana dal ile karşılaştırmada kapsam dışı yol yok.

## Ek 1 — G73

`KEMGU_KESINTI_SAYAC=1 make calistir_x86_bolum_kesinti` rc 0 (21,22 sn)
ve aynı ortamda `make test_secili TABAN=d994923e` rc 0 (21,78 sn).
41 TCG açılışı, iki tohum ve 20 kesinti. [Ölçüm ve sınırlar](codex83_bulgular.md).

## Ek 2 — Ortak SATA imajı

- `build/dalga12-sata.img` tek Make ürünü. Disk, disk hatası, MSI, donanım, PCI16, kapat ve RAM disk kapıları aynı tabandan ayrı seyrek kopyalar açar. Konuk yazmaları diğer kapılara taşınmaz. Tek başına çalıştırılan betiğin eski oluşturma yolu da sınandı.
- Önceki MBR/FAT32 imajıyla 68.157.440 baytın tamamı eşleşti. SHA-256 `a549f02d9f91f78b221e897a66460bc874210adf620e4a6d020e14309f2893c9`. Çıkarılan 67.108.864 baytlık FAT içeriği de aynı, SHA-256 `936a732a6c615e751b2602fdf4e149769438dc6c24eb7667982252988620adee`. Özel kopyanın ilk baytını değiştirince ortak ürünün karması değişmedi.
- Kapsam, kayıt, bütçe, taşınabilirlik ve paylaşım (1.494 sahiplik, 0 çakışma) geçti. Eski sürücü lint güncel ana dalda da Dalga 43 kapsam kuralı nedeniyle rc 2.
- QEMU kabul provası klavyesiz fiziksel seri giriş, ses bağlantısı, yüksek PCI bölgesi, PCI sürücüsü ve KEMGU bölümü yazımını ölçülmedi olarak bildirdi. Bunlar fiziksel kabul kanıtı sayılmadı. Tam takım günlüğünde de aynı beş kayıt var.
- `make test_secili TABAN=309ed5c1` Makefile için tam takımı seçti. İkinci tam koşum engellenerek bütün açık eşlemeler (14 hedef) çalıştırıldı, rc 0. Güç kesintisi, büyük disk ve PC matrisi dahil. Ortak imaj koşum sonunda da bayt bayt aynı.
