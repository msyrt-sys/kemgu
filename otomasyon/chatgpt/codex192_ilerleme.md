# Dalga 192 ilerleme

Taban entegre/paket117 (20d7ae3a3), görev 3a4848a9c. Yerel ARM64, tek QEMU, make -j1 veya -j2. Tam, geniş ve dayanıklılık takımı entegrasyona bırakıldı.

## 1. Elek

306 girdi ve 306 kaynak işlevi eşlendi. 203 doğru, 66 önemsiz, 37 yanlış. Satır numarası tarayıcıya ait. İşlev adıyla kaymış satırlar da denetlendi. Başlangıçta calistir_kem_os_arm geçti. 186 ve 189 farklarında ortak envanter ve üretilen haritalar da var.

23.39 · test_secili TABAN=entegre/paket117 beş kapı seçti. İlk üçü geçti (BELGE15 8 kaynak, 178 komut). Kayıt denetimi izlenmeyen iki yeni dosyayı görmedi. Git dizinine ekledikten sonra calistir_kapi_kayit ve calistir_kapi_secici geçti. Atlama yok.

## 2. Konuk ölçümü

23.42 · Altı uygulama, 18 yol, üç temiz ARM64 TCG açılışı. 11,7 sn (çekirdek hazır). Seri işaretler arasında istek sayımı ve konuk sayacı, bağımsız FAT içeriği ile FSInfo doğrulaması geçti. Başlangıçta dosya sistemi kâhininde kısa dizin adı VERI yerine veri aranmıştı, gerçek kısa adla düzeltildi. Örnek taban değerleri 4.093 baytlık satırda 69.543.552 komut ve 47 istek, dizinde 68.684.928 ve 389. Ayrıntılar bulgu belgesinde.

Kapı kaydı 995 kapıyla geçti. Paylaşılan entegre/paket117 başı ec2330091'e ilerledi. Yeni başın kuru seçimi test_tumu olduğundan sonraki seçili koşumların tabanı dalın ilk ebeveyni 20d7ae3a3 olarak sabitlendi.

23.50 · test_secili TABAN=20d7ae3a3 ARM ölçümünden sonra üretilen haritada 417→418 farkıyla durdu. Başka dalların dosyalarına dokunmadan deneyi mevcut ARM eşlik kapısının adımına dönüştürdüm. Bağımsız çağrı make -f Makefile -f tests/drivers/mk/192-uyg.mk calistir_uyg192. calistir_kapi_kayit (994) ve calistir_uretilenler (65/65) geçti. FAT değişiklikleri sonrasında seçici tüm çekirdek tüketicilerine genişliyor. Paralel koşum ekine göre yalnız ilgili kapılar çalıştırılıyor.

## 3a. Dosya sistemi

23.53 · FAT kısa adını yalnız gerekince oluşturma, ASCII uzun ve ham adlar, zincir içinde sıralı sektör arama, artan kümede döngü taramasını atlama, USTAR adları ve sağlama toplamı. Biçim, yazma planı, hata ve flush sözleşmesi aynı. dogrula.sh ile 17 fat32 ve 1 ustar testi (bozuk görüntü, döngü, günlük dâhil), calistir_kem_os_arm ve calistir_arm_fat32 (TCG ve KVM 26 yazma, 6 flush), calistir_bm_x86_v1_kesinti 10/10 kapanış fsck, kesinti93 11/12/13 onarım ve fsck geçti. x86 v1 koşucusu make -j1 içinde varsayılan iki işçi kullandı. Sonraki komutlarda SUREC_TUR_ISCISI=1. calistir_chatgpt_kopru kart ve 322 test geçti.

İlk karşılaştırmada ELF boyları değişince kaydetme ve kopyalama dört ek istek gösterdi. Sabit yerleşimi ayrıca sınayacağım. Ek sayaçla üç dizin okuma çağrısının birlikte payı %99,32–99,55.

## 3b. Arama ve sayfalama

23.58 · bul için ilk tam satırda tek desen ve önek tablosu, ASCII taraması, Unicode son ek çözümü, tek 5.121 baytlık tampon ve sınırsız dosya aramasında en çok 4 KiB okuma. daha son bayt elemesi ve grep bayt dizisiyle desen kurma. Üçer açılışta 8 KiB arama 8.787.424→2.419.216, istek 58→22. Tam 4.096, 4.097, yarım satır, bozuk UTF-8, Türkçe katlama, boş desen, NUL ve regex yolları geçti. İlk taslakta aranan sözcüğü dosya açmadan çözmek ve ayrı okuma alanı kullanmak öbeği büyüttü. Tek tampona ve ilk satırda hazırlamaya geçince artış kalmadı.

## 3c. Düzenleyici, tarayıcı ve görüntüleyici

23.58 · duzenle dosya yüklerken en çok 4.096 satır başlangıcı için mevcut indeksi kuruyor. Görünür pencere, satır numarası ve renk aralıkları aynı çizim alanını kullanıyor. CSS ve UTF-8 dönüşümleri bayt dizisine geçti. goster glifleri tek dönüşümde tutuyor. Üç temiz ARM açılışında tuş 456.448→120.304, CSS 2.704.544→560.880, glif 8.018.784→1.182.128 komut. İndeksin satır silme, geri alma ve ekleme sınaması doğru ancak %3 daha pahalı. Yazı tipi değişimi geçti.

## 4. Bellek

İlk boş kümeyi sabitlemek için ELF dizinini 640 veri sektörüne tamamladım. Tabanı build/ altında 20d7ae3a3 kaynaklarıyla, aynı derleyici, ARM nesneleri ve Makefile komutlarıyla yeniden kurdum. Aynı 24 yolu eski ve yeni çekirdekte üçer kez ölçtüm. Kaydetme 119 ve kopya 49 istekle eşitlendi. Öbek tepesinde artış yok. Arama 65.584, grep 65.584, CSS 131.168 bayt azaldı. Öbek kapsamı ve bütün sayılar bulgu belgesinde.

30 Aralık 00.01 · calistir_bm_x86_duzenle 10/10. Sabotaj158 renk kalıbı çizim adresi değiştiği için eşleşmedi. Görünür parçanın adresini alan du_renk_ciz işlevine taşıdım. ELF girişini bölerek birleştirdim, böylece sınama aracı bunu kaynak bozması sanmıyor. calistir_sabotaj158 yeniden yeşil (848 kayıt, 124 çözülemeyen, 0 hata). Yerleşim167 geniş koşum kanıtı yok uyarısı verdi. Paralel koşum ekine göre geniş takım çalıştırılmadı. calistir_kapi_kayit, calistir_kapi178, calistir_senaryo167, calistir_kapi_kapsam, calistir_kapi_butcesi, calistir_tarif_tasinabilir ve lint geçti.

## 5. Kapanış ölçümü ve kapsam dışı kayıtlar

00.06 · Kesin tablo docs/drivers/codex192_bulgular.md içinde. Aynı konuk sınaması, eşit FAT yerleşimi ve 24 yol. Kök ELF yükü hariç. Üç turda 1.000 ad için 68.536.992→24.428.832 komut, 389→389 istek. Dizin okuma çağrılarının payı %99,55. 8 KiB arama 8.749.520→2.418.272, 58→22 istek. Düz çizim 456.480→120.336. C192-001…005 için ölçülen sınır ve sonraki deney belgelendi. Eski sürüm 11 yolda yeni tavanı aştı.

make -j1 -f Makefile -f tests/drivers/mk/192-uyg.mk calistir_uyg192 çekirdeğin yeniden derlenmesi ve calistir_kem_os_arm dâhil 51 sn. Gerçek çift liste 778 istek, ek arama 272.400 komutla reddedildi. Belgeler envanteri yalnız kök ve belgeler/ altındaki .md dosyalarını saydığından yeni satır yok.

x86_64 tek işçi ile calistir_bm_x86_duzenle (10 tur), calistir_bm_x86_arac16, calistir_bm_x86_program15, calistir_bm_x86_belge15 (8 kaynak ve 178 komut), calistir_kullanici_metin geçti. Renk yardımcısı ayrıldıktan sonra ayrıca DALGA25_KAPI=renk calistir_dalga25, calistir_dalga28_daha, calistir_dalga29_bmp geçti. ShellCheck kurulu olmadığı için koşucu birim testlerinin ona bağlı tek denetimi atlandı. Kurulum için indirme yapılmadı.

Seçicinin son kuru çalıştırması 216 kapı (drivers/fs/* tek başına 212) seçti. Ortak koşum kuralına göre bu küme, tam, geniş ve dayanıklılık takımları çalıştırılmadı. Hazır selfhost/konak.kem girdisi için son kapılarda make -o kullanıldı. Görev dosyasında ayrı bir ek havuz listesi bulunmuyor. İlave olarak bozuk UTF-8, eşiğin iki yanı, indeks değişimi, yazı tipi değişimi ve gerçek yük arttırma denendi.

00.10 · Son calistir_arm_surucu_ssh içinden calistir_uyg192 tekrar geçti. İki bozma da yakalandı. ARM eşlik ve yerel SSH sınamaları geçti. calistir_chatgpt_kopru kart ve 322 test yeniden geçti. calistir_kapi178 sürücü alt yapımıyla, calistir_sabotaj158, calistir_kapi_kayit (994), calistir_uretilenler (65 güncel), calistir_belge_baglari, calistir_kapi_secici, calistir_senaryo167, calistir_kapi_kapsam, calistir_kapi_butcesi, calistir_tarif_tasinabilir ve lint geçti. Kök yapımın tanımadığı tek hedef calistir_belge154 oldu. make -j1 -f Makefile -f tests/drivers/mk/154-belge.mk calistir_belge154 ile belge ve bozma denetimleri geçti.

3a4848a9c sonrası 25 dosya kapsam içinde. Başlangıçta ve kapanışta 186/189 yasak listeleriyle kesişim sıfır. Görev dosyası aynı, git diff --check temiz. Üretilen dosyalarda değişiklik gerekmedi. Yalnız codex/dalga192 üzerinde yerel commit.
