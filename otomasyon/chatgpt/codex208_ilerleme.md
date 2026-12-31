# Dalga 208 ilerleme

Başlangıç `4ede3f827` (ortak ata `4d8c1843f`). Paralel koşum eki uyarınca tam, geniş ve dayanıklılık takımı entegrasyona ait. Her bölümde seçicinin çıktısı önce çalıştırmadan incelenir. Tam takıma genişlerse yalnız bölüm kapıları çalışır.

## 1. Harita

`tools/kosucu/harita208.py` zaman dökümünü, profil CPU saniyesini, 12 paylık kabul tablosunu ve make önkoşullarını birleştiriyor. 1.518 kayıt, 2 hata, duvar 3.681,595 sn. İlk graf 361 hedef. Ölçüm eksiği olan genis189 tek başına 11/11 geçti (2,38 sn). Eski günlüğün anahtar tekrarları ve süreç senaryoları ayrı sayıldı.

`hiz179_arm` 11,962 sn, `akis184_arm` soğuk 200,647 sn (kâhin 199,72 sn), ARM KVM ve 42 açılış denetimi başarılı. `dalga64_test.py` 12/12. `make -j1 test_secili TABAN=4ede3f827` 5 kapı seçti, yüzey haritası bayat olduğundan rc=2. Üretim son commit'e bırakıldı.

## 2. Ortak ürün

IR çalışma zamanı ile tarihsel RAMFB imajı doğrulanan ortak depoya alındı. `calistir_takim208` 3/3, 0,99 sn. Aynı boy ve zaman damgasında araç, kaynak, modül, çalışma zamanı ve bayrak değişimleri ayrıştı. İki okuyucu bir kez üretti. Yabancı damga, eksik grup ve bayat bayt reddedildi. Seçici 19 hedefe genişledi. Paralel koşum eki gereği bundan sonra bölüm kapıları ve kapanış listesi kullanıldı.

## 3. Sıra

Eski sırayı ve yeni tek pay önceliğini aynı önkoşul grafında karşılaştırdım. 12 CPU payı ve 16 GiB tavanla üç etkin yuva varsayımı 75,55 dk veriyor. 74 dk koşumunun yuva kaydı yok. Sıra denemesi ve 182 geçti (5 + 22 test). Bütçe kapısında 58 koşucu testinden shellcheck gerektiren biri atlandı. Köprü kart + 323 geçti. ARM akışının sıcak tekrarı 19,544 sn.

## 4. Parçalar

Boru 4+5, PS/2 1+4+5 tur, ARM ağ 2+3×imaj, temiz klonun sanal imajları ve grafik sınamaları iki mimari, akış184 bağımsız ELF'ler. Seri QMP ve konak şemsiyesi alt make ile zaten parçalı. Başarılı komut, eksik, çift ve fazladan sonuç, ikinci işçi istisnası ve 17 dönüşü sınandı. 208 8/8, 152 5/5, kurulum birimleri 4/4. Kayıt (437 kısa kapı) ve 178 tarif dosyası geçti. İlk boru çağrısındaki Python anahtar sözcüğü hatası düzeltildi. Soğuk ARM koşumundan sonra oturum104'te kilit açma hücresi 15 sn içinde gelmedi. Gerçek QEMU tekrarları aşağıda.

## 5. Olaylar ve ölçüm kuyruğu

PS/2 iki işçiyle 182,62 sn, 10 ayrı tur ve 3 parça geçti. MCS artık UART veya süreç çıkışını bekliyor. Oturum104 her maske hücresini bekliyor. ARM zaman oranı, bilet kilidi ve paralel asal ölçümleri tam pay istiyor. 208 9/9, 182 22/22, bütçe 58 (bir atlama), toplam 8,25 sn. Alt make takibi haritayı 485 hedefe çıkardı. 13 yeni tekil ölçüm geçti. Benzetimde eski kaynak ve sıralama kuralları ayrıldı. Yeni örnekler yalnız yerel medyan yokken kullanılıyor.

## 6. Adların korunması

Boru 9/9, 251,17 sn. `kanit208.py --taban 4ede3f827` 436 önceki kapı + yalnız 208, 238 senaryo çağrısı (228 tekil), 239 tam takım bozması (235 tekil) buldu. Değişen satır numaraları kimlikten çıkarıldı. Bu karşılaştırma tarif ve envanter üzerindedir. Gerçek günlükte borunun altı senaryosu, dokuz parçası ve PS/2'nin on turu karşılaştırıldı. Eksik, fazla ve aynı sayıda farklı ad kopyaları reddedildi. 208 + kayıt geçti (3,70 sn).

## 7. Bozmalar

Aynı kâhin önce sağlam, sonra bellekte tek değişiklikle çalıştı. Parça listesinin denetimini kaldırma, bayrağı anahtardan çıkarma, aynı boydaki bayat ürüne damga sormama ve 17 çıkışını yutma ayrı ayrı kırmızı. Sözdizimi ya da yükleme hatası bozma başarısı sayılmıyor. 208 17/17, 1,48 sn.

## Ek ölçüm ve ikinci parçalama

Ağ kapısı 271,84 sn, bunun 249,386 saniyesi LLVM. ARM56'daki 123 programın her birinin ELF üretimi ve yürütmesi sıralı kaldı, farklı programlar iki ayrı işçiye dağıtıldı. Bu bölüm başlamadan diğer ağ işleri biter. İlk ARM akışında altı ELF ve altı görev doğrulandı (20,64 sn). 208 18/18. Seçici ve 158 ara kontrolünde yüzey haritası ile satır numarası envanteri yenilemeyi bekliyor.

## Önbellek sınırı

Tarihsel ARM imajında bilinmeyen gömülü dosyayı ve kapalı önbellek kipini doğruladım. Bu durumda imaj özel dizinde üretilir. 208 19/19, 1,47 sn. 104'te yıldızlar tam göründü ama terminal 42,713 sn konak, 15,000 sn etkin süre sonunda gelmedi. Son görüntüden kök neden aranıyor.

## Olay tekrarı ve model denetimi

`git show 4ede3f827:tests/qemu/oturum104.py` ile alınan sınama, önbellek kapalıyken de giris bölümünde 114. satırda aynı başlığı beklerken kırmızı. İki ayrı tanıda (42,828 ve 43,706 konak saniyesi) görev çubuğu çizildi, sekiz yıldız ekranda kaldı. QMP'de ksv_kilit_deneme sıfır ve konuk kbk_bekle içinde. C208-001 olarak bildirildi. Ürün kodu kapsam dışı, kabul koşulu korunuyor.

`calistir_arm_masa_eslik calistir_arm_mcs_ilerleme calistir_arm_zaman_orani calistir_arm_smp_kilit calistir_arm_smp_paralel` birlikte -k ile 291,81 sn. Yalnız 104 önkoşulu kırmızı. MCS 4×100/100. Paralel asal 2,853 kat, CPU 0,79 nedeniyle kâhin ÖLÇÜLEMEDİ kaydetti. İkinci bir bağımsız ölçüm planlandı.

Model eski ve yeni süreleri ayırıyor. Eski koşucuya da kesinti93'ün erken başlatılması eklendi. Kurulumun iki 512 MiB konuğu için mevcut ek pay korunuyor. 208 21/21, 182 22/22, 3,16 sn.

## Kapı ve belge denetimi

208 22/22. ARM56 program adı kıyası, eksik ve çift ad denetimi eklendi. 178 ve kapı kaydı geçti. İlk belge kontrolü envanter kapsamını aştığım için kırmızıydı. Yalnız okur belgelerini sayan envantere araştırma notunu eklememek gerektiğinden önceki dalgalar gibi sadece başlık bırakıldı. Belge bağları ve 154 tekrarı geçti (5,79 sn).

## Tekil ölçümler

Temiz klonda kurulum 505,33 sn. İki mimaride açılış, kabuk ve masaüstü geçti. Kılavuzun iki yönetici adımı ile fiziksel USB adımı çalıştırılmadı. Çekirdek önbellek kapısı 70,43 sn, bozuk nesne ve farklı gömülü veri dahil geçti. Akış184 x86 111,95 sn, altı ELF ve senaryolar tamam. 13 konak ölçümünden sonra kalan 14 alt hedef de ayrı tarif kayıtlarıyla tamamlandı. 485 hedefte süre eksiği yok. Profildeki CPU ve duvar süreleri aynı kapsamda toplandı. 208 23/23 ve koşucu 58 (bir atlama) 6,92 sn.

## Gerçek olumsuz sınama

İç paralellikteki ilk ARM ağ koşusu 201,09 sn sonra panik0 konak süresi aşımıyla durdu. Başarıya çevrilmedi. Linux borulu döküm yardımcısında yalnız beklenen SIGABRT süreci için 182'nin bir baytlık core sınırı kullanıldı. Aynı dosya 0,0084 sn, rc=-6, boş stdout ve PANIK tanısını verdi. Beş saniye ve tam tanı karşılaştırması korundu. Bağımsız paralel asal tekrarı 38,95 sn, rc=0, hızlanma 2,507. CPU=0,79 ile ikinci kez ÖLÇÜLEMEDİ olduğundan hız kanıtı sayılmadı.

## Kapanış · 30 Aralık 2026

- ARM ağ yeniden 187,60 sn, iki işçi, RAMFB isabeti. İlk ve son yeşil kayıtta 123 ARM56 programının adları eşit. Oturum104'ün kalan pencere, terminal, ekran ve dosya senaryoları, arm86 ve ayrı kurulum QEMU kapısı (54,12 sn) geçti. Kapsam dışında kalan ürün sorunu C208-001 nedeniyle oturum104 giriş ve bu önkoşula bağlı masa eşliği kırmızı.
- `python3 -B tools/kosucu/kanit208.py --taban 4ede3f827` ile son envanterde 436 → 437, 238 → 238 ve 239 → 239. İki akış, boru, PS/2, kurulum ve ARM ağ parça günlükleri denetlendi. Yeni bozma yardımcısı 158'in genel taramasında tek dolaylı aday. Toplam 930 kayıt, 205 çözülemeyen, denetleyici hatası sıfır.
- `python3 -B tools/kosucu/benzet208.py` ile üç etkin yuva eski 74,19 dk, yeni 73,06 dk. J=10 eski 34,98 dk, yeni 36,13 dk. J=12 eski 36,06 dk, yeni 35,70 dk. 74 dakika için gerçek J bilinmiyor. Yalnız benzetimde 40 dk altı. Aynı yuva sayısında her durumda hızlanma yok.
- `make -j1 calistir_takim208` 23/23, 1,43 sn. `calistir_kosucu` iki make veritabanında da yok. Bütçeden gelen 58 koşucu sınamasında shellcheck gerektiren bir atlama.
- `make -j1 -k calistir_sabotaj158 calistir_kapi_kayit calistir_kapi_kapsam calistir_kapi_butcesi calistir_uretilenler calistir_belge_baglari calistir_tarif_tasinabilir calistir_chatgpt_kopru calistir_takim182 calistir_kapi_secici` geçti, 93,39 sn. Geniş koşum kaydı bulunmadığı için yerleşim doğrulanmadı uyarısı var.
- `make -j1 -k -f Makefile -f tests/drivers/Makefile.drivers calistir_kapi178 calistir_belge154 lint` geçti, 19,80 sn. Yüzey haritası ve 158 envanteri kendi üreticileriyle kapanışta yenilendi. Tablolar son commit'te.
- `git diff --check 4ede3f827` temiz. Görev tabanına göre 38 yol izinli. `origin/main` ile dalga başlamadan önce de 1.845 yol farklıydı. Dal, görev dosyası ve derleyici kaynakları değişmedi. Tam, geniş ve dayanıklılık takımı çalıştırılmadı. Görev dosyasında ayrıca adlandırılmış ek havuz bulunmuyor.
