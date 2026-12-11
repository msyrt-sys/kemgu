# Dalga 37 — SSH istemcisi

## 0. RFC 8439 ve RFC 5869

- ChaCha20 akışı, beş uzuvlu Poly1305 ve AEAD, kısmi blok ve boş girdi dahil RFC biçimlerini işler. Doğrulama bütün etiket sözcüklerini karşılaştırır ve çıktı tamponuna ancak doğrulama başarılı olursa yazar.
- Eski HKDF çağrıları var olan SHA-256 çekirdeğine yönelir. Dosya şifreleme örneği türetilen anahtarı kullanır.
- C ve öz x86 QEMU konuklarının her birinde 43 kripto vektörü, 33 SHA-512/HKDF vektörü ve Python `cryptography` ile bağımsız karşılaştırılan 1.000 tohumlu AEAD girdisi geçti. Pozitif çözme ve bozulan son etiket baytında çıktı tamponunun korunması ölçüldü.
- 26 bitlik taşımanın ilk uzva katılmasındaki 5 katsayısı, iki derleyici için ayrı konuk kopyalarında 4 yapıldı. Üç Poly1305 vektörü iki koşumda da farklı çıktı verdi. `calistir_stdlib_check` ve `calistir_kripto_kosum` geçti.

## 1. Aktarım çerçevesi

- SSH sürüm satırı, 35.000 bayt paket tavanı, bilinmeyen ileti türü reddi, 32 bit sıra numarası devri ve istemci öncelikli KEXINIT anlaşması eklendi.
- C ve öz birim kapıları sürüm, algoritma, kısa paket, fazla uzun paket ve yanlış ileti türü şekillerini geçti. Bilinmeyen ileti türü denetimi kaldırıldığında iki test ikilisi de 16 koduyla düştü.

## 2. X25519, Ed25519 ve NEWKEYS

- C ve öz x86 QEMU konukları yerel Paramiko 2.12 ile NEWKEYS alışverişini tamamladı. Paramiko'nun desteklediği Curve25519 takma adı kullanıldı. Gerçek host anahtarının imzasında bir bit çevrilince iki konuk da bağlantıyı reddetti.
- RFC 4253 A–F anahtarları ve ikinci özet bloğu, iki derleyicide Python SHA-256 hesabıyla eşleşti. Dalga 36 OpenSSH regresyonu, Bölüm 1 çerçevesiyle C ve öz konuklarında geçti.

## 3. Şifreli aktarım ve yeniden anahtarlama

- OpenSSH ChaCha20-Poly1305 paket uzunluğu ve gövde için ayrı anahtar kullanır. Paramiko ile AES-128-CTR ve HMAC-SHA256 anlaşılır. Her iki kipte doğrulanmış paketler üst katmana teslim edilir.
- C ve öz x86 QEMU konukları OpenSSH ChaCha20-Poly1305 ile şifreli hizmet isteği ve yanıtı alışverişi yaptı. Paramiko AES-CTR'de eşiği geçici olarak sıfır yapan kopyalar, ikinci NEWKEYS alışverişinden sonra şifreli hizmeti doğruladı.
- Bağımsız Python şifreleme ve MAC vektörleri iki derleyicide eşleşti. Gövde sayacı 1 yerine 0 olarak başlatılınca iki ikili de şifreli aktarım vektöründe 1 koduyla düştü.

## 4. Sunucu anahtarının kaydedilmesi

- C ve öz konuklarında ilk bağlantı verilen SHA-256 parmak iziyle onay istedi. Hayır cevabı kayda izin vermedi. Evet cevabından sonra aynı uç ikinci kez istem açmadan doğrulandı ve o uçta değiştirilen anahtar Türkçe uyarıyla reddedildi.
- QEMU kâhini parmak izini Python ile bağımsız hesapladı ve KEMGU evindeki `known_hosts` satırını sunucu açık anahtarıyla karşılaştırdı. Çelişen kaydı eşleşme sayan mutasyon iki derleyicide 2 koduyla düştü.

## 5. Parola, kullanıcı anahtarı ve anahtar üretimi

- `ssh` parola girişini yankılamadı ve Ed25519 kullanıcı anahtarıyla SSH imzası gönderdi. C ve öz x86 QEMU konuklarında Paramiko doğru parola ve anahtarı kabul etti, yanlış parola ve anahtarı reddetti.
- `ssh-anahtar uret` şifresiz OpenSSH V1 özel dosyası ile `.pub` satırını yazdı. QEMU'da yeniden üretme denemesi önceki dosyayı korudu. V1 eş kontrol sözcüklerinden ikincisini değiştiren mutasyon iki derleyicide 2 koduyla düştü.

## Ara tam takım 5

- İlk koşum `5271bce9` üzerinde `make -k -j10 --output-sync=target test_tumu_olcum` ile tamamlandı. Çıkış kodu 2. Duvar saati 18 dk 38 sn, 241 ölçülen kapı.
- HKDF sarmalayıcısı ayrı modülde de tip denetiminden geçecek biçimde bağlandı. Kabuk kılavuzuna iki SSH komutu eklendi ve yardım kâhini tireli adı okuyacak biçimde güncellendi. Kapı yüzey haritası yeniden üretildi.
- İlk koşum kayıtları `build/dalga37/ara-5.log` ve `build/dalga37/ara-5-rapor.txt`.

- Düzeltilen `85cfb1f4` revizyonunda aynı komut 20 dk 41 sn sürdü. 240 kapının ve tüm tarif satırlarının çıkış kodu 0. `calistir_bm_x86_belge15` 166,367 sn ile 142 sn bütçe uyarısı verdi.
- İlk koşumdan kalan 14 tanı dizini nedeniyle ölçüm sarmalayıcısının çıkış kodu 2 oldu. Tanılar `build/dalga37/ara-5-tanilar` altına taşındı. Aynı başlangıç kaydıyla disk denetimi tekrarlandı ve sıfır geçici dizinle 0 döndürdü. Kayıtlar `build/dalga37/ara-5-tekrar.log` ve `build/dalga37/ara-5-tekrar-rapor.txt` ve `build/dalga37/ara-5-disk-son.log`.
- C ve öz QEMU konukları ayrıca OpenSSH 9.6'nın ürettiği şifresiz Ed25519 özel anahtarıyla yerel OpenSSH sunucusunda doğrulandı. Kayıt `build/dalga37/5-openssh-kimlik.log`.

## 6. Oturum kanalı

- C ve öz x86 QEMU konukları Paramiko sahte kabuğuna `LANG=deney`, `xterm-256color` ve 160×50 hücre bildirdi. Klavye girdisi `abc\r` olarak karşıya ulaştı ve uzak çıkış kodu 7 döndü.
- Ayrı exec oturumunda konuk EOF gönderdi, standart hata konsolda kaldı ve uzak çıkış kodu 23 oldu. 32 KiB alım penceresini aşan 48 KiB ikili çıktı FAT dosyasına taşındı. İki derleyicide SHA-256 `6259f97552040ac666675d880bc70bdc04df7df57e521a3ed24a34c4f740448b`.
- Pencere denetimine bir bayt tolerans ekleyen mutasyon C ve öz birim kapılarında 6 koduyla düştü. `window-change` kanal isteği ekran boyutu değişimine bağlandı. Masaüstü boyut bildirimi Bölüm 9'da ölçülecek.

## 7. Canlılık denetimi ve zaman aşımı

- Uzak uç sessiz kalınca `keepalive@openssh.com` gönderilir. Üç yanıtsız isteğin ardından oturum hata verir. TCP kapanışı ile paket zaman aşımı ayrı bildiriler verir.
- C ve öz x86 QEMU konuklarında yerel Paramiko sunucusu yanıt veren, üç isteği yanıtsız bırakan ve TCP'yi kapatan kiplerde sınandı. Test kopyasındaki aralık 500 ms, normal aralık 10 saniye.
- İstek adının sonunu `.net` yapan mutasyon C ve öz birim kapılarında 9 koduyla düştü.

## 8. Tam ekran SSH terminali

- C ve öz x86 QEMU konukları yalnız loopback'teki root'suz OpenSSH 9.6'ya şifresiz Ed25519 anahtarıyla bağlandı. ForceCommand kâhini 160×50 terminali, yukarı okunu, Ctrl+C'yi ve UTF-8 `Ağaç İş` girdisini doğruladı.
- QMP framebuffer karşılaştırması kırmızı Türkçe metni ve alternatif ekran kapandığında geri gelen ana satırı doğruladı. VT girdisinin düşük bitini değiştiren mutasyon iki QEMU konuğunda ilk renkli satır karşılaştırmasını düşürdü.
- OpenSSH'nin kanal onayından önce gelen genel hostkeys isteği ayrıştırılıp geçiliyor. Bölüm 6 Paramiko kanal regresyonu iki derleyicide yeniden geçti.

## 9. Masaüstü SSH

- Masaüstü terminali `ssh` komutunu kanal borularıyla başlatıyor. Çocuk süreç terminal boyutunu ABI üzerinden alıyor. Pencere sürüklenince yeni ölçüm SSH `window-change` isteğine dönüşüyor.
- C ve öz x86 QEMU konuklarında yerel OpenSSH önce 32×8, ardından gerçek fare sürüklemesinden sonra 22×5 hücre gördü. ForceCommand `SIGWINCH` olayında 176×80 pikseli ve ardından gelen tuş dizilerini doğruladı.
- Masaüstünün yeni boyutu yayımlamasını kaldıran mutasyon iki derleyicide OpenSSH `SIGWINCH` denetimini düşürdü. Süreç ABI kapısı x86_64'te 66, ARM64'te 25 denetim geçti.

## 10. SFTP ile dosya aktarımı

- `ssh kopyala` SFTP v3 kanalıyla tek dosya alıyor veya gönderiyor. Uzak dosya için STAT ve gerçek EOF doğrulanıyor. İndirme, geçici dosyadan hedefe ancak SFTP CLOSE başarılı olduktan sonra taşınıyor. Var olan hedef dosyalar korunuyor.
- C ve öz x86 QEMU konukları loopback Paramiko SFTP sunucusuyla her iki yönde 49.157 bayt ve boş dosya aktardı. Parçalı paketler, kayıp uzak dosya ve mevcut yerel hedef de sınandı. Her iki yönde SHA-256 `1cffaf7eb37fb1067e0644d4001b8fd620196a458749862efc24bda8e00b2025`.
- En kısa paket boyunu bir bayt düşüren mutasyon C ve öz birim kapılarında 3 koduyla düştü.

## Ara tam takım 10

- `make -k -j10 --output-sync=target test_tumu_olcum` 27 dk 51 sn sürdü. 240 kapı geçti, ölçüm sarmalayıcısı 0 döndürdü. Disk denetimi koşum öncesi ve sonrası sıfır geçici dizin saydı.
- Sekiz süre bütçesi uyarısı kaydedildi. En büyük fark `calistir_bm_x86_acilis_suresi` hedefinde 656,636 sn ve 77 sn bütçeydi. Kayıtlar `build/dalga37/ara-10.log`, `ara-10-zaman.tsv` ve `ara-10-rapor.txt`.

## 12. Oturum anahtarlarının temizlenmesi

- AES-CTR çizelgesi, ChaCha20 anahtarları, HMAC anahtarı, sayaç, oturum kimliği ve dolgu tohumu `sabitsüre` dizilerinde tutuluyor. X25519 sırrı ve anahtar değişimi türetim tamponları başarı ve hata yollarında sıfırlanıyor.
- C ve öz ile `calistir_dalga37_sil` geçti. QMP, yerel Paramiko (AES-CTR) için 8 ve yerel OpenSSH (ChaCha20) için 6 dolu tamponu süreç hâlâ çalışırken okudu. Kapatmadan sonra aynı fiziksel sayfalardaki tamponlar sıfırdı.
- Giden şifre durumunu sıfırlamayan test kopyası iki derleyicide de derlendi. QMP, AES-CTR'de 3 ve ChaCha20'de 2 sıfırlanmamış tampon buldu. Temiz kaynak iki derleyicide yeşil.

## 13. Türkçe bağlantı tanıları ve çıkış kodları

- Etkileşimli SSH ve SFTP aynı yerel hata kodlarını kullanıyor. Değişen sunucu anahtarı 3, ortak algoritma yokluğu 4, SSH sürümü uyuşmazlığı 5 döndürüyor.
- `calistir_dalga37_tani` C ve öz x86 QEMU konuklarında başarılı parola doğrulamasını, aynı adreste farklı sunucu anahtarını, anahtar değişimi ve şifre listesi uyuşmazlıklarını ve SSH-1.5 sürümünü sınadı. İlk iki ret kimlik bilgisi istemeden gerçekleşti.
- Sürüm hatasını 1'e indiren mutasyon iki derleyicide de derlendi. Türkçe ileti doğru kalsa da kâhin beklenen 5 yerine 1 buldu.

## 14. Spark anahtar kurulumu

- Donanım kılavuzunda KEMGU'da Ed25519 anahtarı üretme, açık anahtarı Spark hesabına ekleme ve sunucu parmak izini doğrulama adımları var.
- `calistir_dalga37_spark` iki x86 QEMU konuğunda KEMGU'nun ürettiği açık anahtar eklenmeden önce OpenSSH'nin reddini, eklendikten sonra kabulünü ve `known_hosts` tekrar kullanımını doğruladı. Sunucu ve yetki dosyası geçici, dinleyici `127.0.0.1` üzerinde.
- Özel anahtar yazıldıktan sonra yayımlanan açık anahtarın bir baytını değiştiren mutasyon iki derleyicide derlendi ve OpenSSH kabulü yerine ret üretti.

## 15. ARM64 SSH aktarım paritesi

- C ve öz derleyicilerle ARM64 QEMU virtio-net üzerinden aynı iki yerel kâhine bağlandı. Paramiko AES-CTR ve OpenSSH ChaCha20 ile NEWKEYS sonrasındaki şifreli hizmet isteği geçti. Geçersiz Ed25519 sunucu pini de reddedildi.
- Şifreli hizmet isteğinin adını değiştiren mutasyon iki derleyicide derlendi. İki sunucu da bağlantıyı kapattı ve pozitif işaretler gelmedi.
- ARM kâhini ortak SSH kodunu ARM TCP motoruna QEMU test imajında bağlıyor. Üretim ARM EL0 kabuğunda SSH komutu ve masaüstü dahil tam parite açık. Bkz. C37-004.

## 16. 8 MiB SFTP ölçümü

- Paramiko'ya 8.388.608 bayt yükleme iki derleyicide hem x86_64 hem ARM64 QEMU konuğunda SHA-256 ile doğrulandı. x86_64 C/öz 0,136/0,074 MiB/sn, ARM64 C/öz 1,431/0,941 MiB/sn. Ölçüm ayrıntıları C37-005'te.
- SFTP her parça tamamlanınca geçici tahsisleri geri alıyor. Yerel Paramiko, parçalı 49.157 bayt yükleme ve indirmede anahtar yenilemeyi zorladı. İki derleyicide dosya özeti eşleşti.
- Dört mutasyon kopyası 8 MiB yüklemeyi tamamladı. Her WRITE verisinin düşük biti değiştirilince sunucu dosyasının özeti beklenenden ayrıldı.

## 17. Kullanıcı kılavuzu

- Kılavuz, sunucu parmak izi, Ed25519 anahtarı, terminal, uzak komut, SFTP ve yerel çıkış kodlarını içeriyor. Konuk kılavuz dizini yeniden üretildi.
- Altı komut örneğinin girdileri QEMU kâhinlerinde bulundu. Yerel OpenSSH terminali, Paramiko PTY/exec ve iki yönlü SFTP, C ve öz x86 konuklarında geçti. Anahtar üretme örneği Bölüm 14 kâhininde çalıştı.
- Kılavuzdaki SFTP örneğinin uzak dosya adını değiştiren mutasyon eşleşme denetiminde düştü. Temiz kılavuz 170 örneği doğruladı.

## 18. Teslim denetimleri

- [Mutasyon envanteri](codex37_mutasyon.md) her bölümün bilinçli değişikliğini ve gözlenen hatayı listeliyor.
- Ayrı bir ölçüm dizininde bırakılan sahte QEMU çalışma dizini disk kapısını 1 koduyla düşürdü. Dizin kaldırıldığında aynı kapı 0 döndürdü.

- Düzeltme sonrası aynı `9532863f` revizyonunda ardışık iki ölçümlü tam takım 0 döndürdü. İlk koşum 19 dk 34 sn, ikincisi 20 dk 41 sn sürdü. İki koşumda da 240 kapı geçti ve disk denetimi sıfır geçici dizin saydı.
- Kayıtlar `build/dalga37/ara-15-tekrar-rapor.txt` ve `build/dalga37/son-2-rapor.txt`.

## Ara tam takım 15

- İlk koşum 18 dk 24 sn sürdü ve 2 döndürdü. Koşum sürerken denenen 8 MiB SFTP düzeltmesinin 32 bit sayaç yolu öz derleyicide geçersiz IR üretti. Bkz. C37-006. 31 tanı dizini `build/dalga37/ara-15-tanilar` altında saklandı.
- 64 bit ABI erişimiyle düzeltilen kaynakta tekrar 0 döndürdü. Bu tekrar aynı ağaçta yapılan iki ardışık teslim koşumunun ilki olarak kaydedildi.

## Ek 1 ve 4. Süreç içi anahtar belleği ve yeniden bağlanma

- `ssh --yeniden` kopan etkileşimli oturumu bir defa yeniden açar. `-i` ile okunan Ed25519 tohumu aynı sürecin `sabitsüre` belleğinde tutulur ve çıkışta sıfırlanır. İkinci bağlantı kendi anahtar değişimini ve sunucu anahtarı denetimini yapar.
- Yerel Paramiko iki derleyicide ikinci oturumu kabul etti. İkinci sunucu anahtarı farklı olduğunda kod 3 döndü. Zorunlu ikinci dosya okuması ve yeniden bağlanmanın kaldırılması ayrı mutasyonlarda yakalandı.

## Ek 2. Yerel port yönlendirme

- `ssh -L yerel_port:uzak_ad:uzak_port`, 127.0.0.1'de tek TCP bağlantısı kabul eder. SSH `direct-tcpip` kanalı iki yönde veri ve EOF iletir.
- C ve öz x86 konuklarında 48 KiB yük, ters çevrilen dönüş verisinin özeti ve yanlış hedef port reddi ölçüldü. QEMU ağ kartına yönlendirilen konak bağlantısı yerel sokete ulaşmadı. İstek portunu bir artıran mutasyon iki derleyicide kırmızı verdi.

## Ek 3. P-256 ve ECDSA sunucu anahtarı

- SSH, P-256 anahtar değişimini ve ECDSA P-256 sunucu anahtarını da anlaşabilir. Özel skalerler `sabitsüre` uzuvlarında taşınır. Mevcut Ed25519 kullanıcı anahtarı biçimi kullanılır.
- Bağımsız OpenSSL tabanlı vektörler ve yalnız P-256 sunan yerel OpenSSH kâhini C ve öz derleyicilerde geçti. x86 kâhini ECDSA parmak izi, tek satırlık `known_hosts` kaydı, tekrar bağlantı ve kullanıcı anahtarını doğruladı. ARM kâhini şifreli hizmet isteğini ve yanlış pini sınadı.
- Modüler skaler seçim mutasyonu iki vektör koşumunda düştü. ECDSA doğrulamasındaki özet bitini değiştiren mutasyon iki x86 konukta imza reddi verdi.
- ARM64 QEMU test imajında ayrıca Ed25519 kullanıcı kimliği, OpenSSH PTY, 160×50 → 80×24 boyut bildirimi ve UTF-8 tuşlar iki derleyicide geçti. PTY sütunundaki bir hücrelik mutasyon iki koşumda yakalandı. Üretim ARM kabuğu ve masaüstü için C37-004 geçerli.

## Ekler sonrası son doğrulama

- `make -f Makefile -f tests/drivers/Makefile.drivers lint test-drivers` ve `calistir_bm_x86_soket` geçti. Aynı koşumda anahtar silme, tanılar, Spark kurulumu, yeniden bağlanma, yerel yönlendirme, ARM64 SSH ve PTY, P-256, SFTP ve x86_64 masaüstü kapıları iki derleyicide geçti.
- Ekleri içeren `b990506e` revizyonunda `make -k -j10 --output-sync=target test_tumu_olcum` 25 dk 27 sn sürdü. 240 kapı geçti. Çıkış kodu 0 ve disk denetiminde önce ve sonra sıfır geçici dizin.
- Kayıtlar `build/dalga37/son-kapilar.log` ve `build/dalga37/ek-son-takim-rapor.txt`.
