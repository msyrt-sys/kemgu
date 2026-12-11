# Dalga 39 ilerlemesi

## 1 — AES-128/256-GCM

- AES-XTS ile ortak AES çekirdeği kullanıldı. AES-256 anahtar açılımı ve 14 tur desteği eklendi. GHASH, anahtara bağlı tablo erişimi olmadan 128 maskeli adımda çalışır.
- Kapı `make -f tests/drivers/Makefile.drivers dalga39-gcm` iki derleyicide yeşil. Dört GCMVS ve beş konak AESGCM vektörü, 96 bit dışındaki IV'ler, sayaç taşıması, bozuk etiket, IV, AAD ve şifreli veri, hatalı boyutlar sınandı.
- Mevcut XTS ve SSH şifreleme kapıları iki derleyicide yeşil.
- Mutasyon, etiket farkına göre reddi erişilemez yaptı. Her iki denetleyici kodu kabul etti, çalışma kapısı ilk vektörde çıkış 1 verdi. Kaynak geri alındıktan sonra dokuz vektör yeşil.

## 2 — Büyük sayı aritmetiği ve RSA imza doğrulama

- P-256 vektör kapısı önce mevcut kodla, sonra ortak Montgomery çarpımıyla iki derleyicide geçti. Aynı 16 bit uzuvlu çarpım RSA'da da kullanılır. Karşılaştırma ve üs bitleri maske üzerinden işlenir.
- `make -f tests/drivers/Makefile.drivers dalga39-rsa` iki derleyicide 19 Python/OpenSSL vektörünü geçti. RFC 8017 PKCS#1 v1.5 ve PSS, sıfır/özet boyu/azami tuz, kısa imza, modüle eşit imza ve yanlış özet kapsandı. RSA doğrulayıcı 2048–4096 bit modül ve en çok 32 bit açık üs kabul eder.
- Mutasyonda PKCS#1 v1.5 karşılaştırma sonucu yoksayıldı. Çalışma kapısı ilk v1.5 vektörünün negatif denetiminde çıkış 24 verdi. Geri almadan sonra iki derleyici yeşil.

## 3 — SHA-384 ve P-256 ECDSA

- SHA-384, FIPS 180-4 başlangıç durumu ve 48 bayt çıktıyla eklendi. Mevcut P-256 doğrulayıcı SHA-384 ve SHA-512 karmalarının en soldaki 256 bitini alır.
- `make -f tests/drivers/Makefile.drivers dalga39-sha384-p256` iki derleyicide 10 SHA-384, 4 geçerli ve 4 bozuk ECDSA durumu geçti. ECDSA kâhini RFC 6979 A.2.5 ve yerel OpenSSL içerir. NIST CAVP ECDSA paketi yerelde bulunmadı.
- P-256 son koordinat eşitliği mutasyonda kaldırıldı. İlk yanlış özet çıkış 40 ile yakalandı.

## 4 — DER ve X.509 v3 ayrıştırma

- DER öğeleri kesin ve sınırlı uzunlukla işlenir. İç içe açma sınırı 16, X.509 sertifika boyutu sınırı 64 KiB. Sertifikadan imzalanan alan, konu/yayıncı adları, UTC geçerlilik zamanı, açık anahtar, DNS SAN, basicConstraints, keyUsage ve extendedKeyUsage çıkarılır.
- `make -f tests/drivers/Makefile.drivers dalga39-der-x509` RSA, P-256 ve Ed25519 sertifikalarını, geçerli/geçersiz DER şekillerini ve tohumlu 10.000 girdi boyunca paniksiz ayrıştırmayı iki derleyicide doğruladı.
- Gereksiz uzun DER uzunluk gösterimini kabul eden mutasyon, `04810142` negatif örneğinde çıkış 11 verdi. Geri alma sonrası kapı yeşil.

## 5 — Sertifika zinciri ve DNS kimliği

- Zincir doğrulaması RSA, P-256 ve Ed25519 imzaları, RTC'den verilecek UTC zaman, DNS SAN, CA/anahtar kullanımı ve yol sınırını denetler. Yalnız tam en sol etikette joker kabul edilir.
- `make -f tests/drivers/Makefile.drivers dalga39-zincir` iki derleyicide 11 zincir senaryosu geçti. Süresi dolmuş sertifika, yanlış ad, güvenilmeyen kendinden imzalı sertifika, imzası yanlış ara ve CA olmayan ara ayrı Türkçe hata verir.
- basicConstraints CA mutasyonunda keyUsage imzalamaya izin verecek biçimde tutuldu. Kapı CA olmayan arada çıkış 35 verdi.

Bölüm 5'in kripto duman kapısı tam takımdaki ChatGPT köprüsüne bağlandı. Aynı kaynak x86_64 ve ARM QEMU'da C ve öz derleyiciyle ağ aygıtı kapalıyken dört hücrede geçti. Tekrarlanabilir giriş `make -f tests/drivers/Makefile.drivers dalga39-kripto-qemu`.

## Ara tam takım 5

İlk yerel `make -k -j10 --output-sync=target test_tumu_olcum` koşumu 20 dk 26 sn sürdü. 241 kapı ölçüldü, çıkış 2. Tek kırmızı `calistir_kapi_yuzey` idi. Yeni kripto duman testi mevcut tam takım köprüsüne bağlandı ve üretilen yüzey haritası yenilendi. Yüzey ve hedefli duman kapısı geçti. İlk günlük `build/dalga39_ara_5.log`, rapor `build/dalga39_ara_5_ilk_rapor.txt`. Düzeltilmiş takım yeniden çalışıyor.

İkinci koşumda yüzey kapısı geçti, `calistir_kapi_secici` ise üretilen ikinci haritayı bayat buldu. `python3 tools/kapi/kapi_haritasi.py --yaz` sonrasında her iki kapı birlikte geçti. Bilinen hata nedeniyle ikinci koşum SIGINT ile sonlandırıldı (rc=130, günlük `build/dalga39_ara_5_tekrar.log`). İki haritanın güncel olduğu ağaçta ara tam takım yeniden başlatıldı.

Üçüncü koşum 19 dk 59 sn sürdü ve 240 kapının tümü geçti. Üst hedef, ikinci koşumun SIGINT ile sonlandırılmasından kalan yedi günlük dizini yüzünden çıkış 2 verdi. Bu dizinler silinmeden `build/dalga39_kesinti_tanilari/` altına taşındı. Aynı başlangıç kaydıyla `make calistir_disk_denetimi` çıkış 0 verdi ve sıfır kalıntı bildirdi. Üçüncü koşum günlüğü `build/dalga39_ara_5_guncel.log`, rapor `build/dalga39_ara_5_guncel_rapor.txt`.

## 6 — PEM ve güven deposu

- Varsayılan güven paketi isteğe bağlı olarak ESP'de `/KEMGU/KOKLER.PEM` yoluna yazılır ve FAT okuyucu ile bayt bayt doğrulanır. `guven ekle` CA sertifikasını `$HOME/.guven/` altında SHA-256 adıyla kaydeder. `guven listele` sistem ve kullanıcı sertifikalarının parmak izini gösterir.
- `dalga39-pem` iki derleyicide konaktaki 121 sertifikayı, CRLF'yi, bozuk PEM sonunu ve sertifika olmayan DER'i sınadı. Son işareti yalnız önekle eşleyen mutasyon çıkış 5 ile yakalandı.
- `dalga39-guven-qemu` her iki x86 derleyicisinde imaj kökünü okudu, yaprak sertifikasını reddetti, farklı kullanıcı CA'sını ekledi, iki parmak izini listeledi ve FAT kaydını doğruladı. Kılavuz ve kabuk yardımı güncellendi.

## 7 — TLS 1.3 kayıtları ve el sıkışması

- X25519, HKDF-SHA256 ve doğrulanan CertificateVerify/Finished ile el sıkışma tamamlanır. ClientHello SNI ve HTTP/1.1 ALPN ilan eder. Çerezli HelloRetryRequest, önceki ClientHello'nun karma iletisini kullanır.
- İki x86 QEMU konuğu, yalnız geri döngüdeki OpenSSL sunucularıyla AES-128-GCM ve ChaCha20-Poly1305 el sıkışmalarını tamamladı. Tam takım duman kapısı bilinen iki AEAD kaydını bayt bayt karşılaştırır ve eski sıra numarasıyla yinelemeyi reddeder.
- HKDF erken türetimindeki `derived` etiketi değiştirildiğinde konuk ilk şifreli kaydı doğrulayamadı ve çıkış 4 verdi.

## 8 — Uygulama kayıtları ve anahtar güncellemesi

- HTTP uygulama baytları doğrulanmış TLS kayıtlarından akıtılır. KeyUpdate iki yönü ayrı yeniler. close_notify ve hata uyarıları uygun kayıt çağında gönderilir.
- `dalga39-tls-qemu`, OpenSSL keylog ve bağımsız QEMU Ethernet kaydından iki şifre takımında GET ile HTTP yanıtını çözdü. `dalga39-keyupdate-qemu` iki derleyicide yeni sunucu anahtarıyla gelen HTTP yanıtını ve yeni istemci anahtarıyla giden close_notify iletisini doğruladı.
- Alım anahtarını yenileme atlandığında KeyUpdate kâhini HTTP kaydının reddedildiğini çıkış 6 ile gördü.

## 9 — TLS negatif protokol kapısı

- Gerçek x86 QEMU TCP bağlantısında TLS 1.2 sunucusu açık sürüm hatası verdi. Ham yerel kâhin, hatalı CertificateVerify, hatalı Finished, beklenmeyen ileti ve yeniden sıralanmış kayıtlar için konuk uyarısını çözdü ve TCP kapanışını gördü.
- Aynı kâhin çerezli HelloRetryRequest'i ve sonrasındaki doğru uygulama yanıtını iki derleyicide doğruladı.
- Finished özet eşitliği mutasyonda kaldırılınca kâhin hatalı Finished örneğinde doğru hata ve uyarıyı alamadı.

## 10 — x86_64 HTTPS indirme

- `indir` HTTP/1.1 ayrıştırıcısını TLS kayıtlarından besler. Aynı köken bağlantıyı kullanır, HTTPS düşürme yönlendirmesini reddeder ve zincirin beş yönlendirmeden sonra uzamasını önler. `-k` açık uyarıyla çalışır.
- `dalga39-https-qemu` her iki derleyicide yerel Python HTTPS sunucusuna bağlandı. Yönlendirmeyi, parçalı gzip gövdesini, aralıktan devam etmeyi, yanlış adın reddini ve `-k` uyarısını gördü. Üç FAT dosyası beklenen 12.850 bayta birebir eşitti.
- Yönlendirme sınırı dörde çekilince test sunucu günlüğünde beş istek gördü ve beklenen altı istek denetimi başarısız oldu.

## Ara tam takım 10

`make -k -j10 --output-sync=target test_tumu_olcum` yerel olarak 20 dk 29 sn sürdü. 240 kapı geçti, çıkış 0. Disk denetimi geçici dizin kalmadığını bildirdi. Zaman raporunda `calistir_bm_x86_belge15` için 165,132 sn (142 sn rapor bütçesi) uyarısı vardı. Günlük `build/dalga39_ara_10.log`, rapor `build/dalga39_ara_10_rapor.txt`.

## 11 — TLS teşhisi

- `tls dene ana_makine[:port]` doğrulanmış bağlantıda sürümü, şifre takımını, ALPN'yi ve sunucunun sunduğu her sertifikanın konu, yayıncı ve SHA-256 parmak izini gösterir.
- İki x86_64 QEMU derleyicisinde teşhis çıktısı doğrulandı. Kâhin parmak izlerini konak DER sertifikalarıyla karşılaştırdı. Yanlış sunucu adı çıkış 1 verdi.
- ALPN çıktı satırının mutasyonu beklenen metni bozdu ve kâhin başarısız oldu.

## 12 — Metin ve HTML görüntüleyici

- `goster --metin` ve `goster --html` UTF-8 metni mevcut pencere sistemiyle görüntüler. HTML kipinde etiketler, yorumlar ve öznitelikler ayıklanır. Dosya sınırı 64 KiB.
- C ve öz derleyiciyle gerçek HTTPS üzerinden indirilen 45 baytlık metin ve 87 baytlık HTML, QEMU ekranında aynı pencere gövdesini üretti. Dosyalar FAT32'de konak verisiyle eşleşti.
- Mutasyonda HTML ayıklaması kapatıldı. Ekran gövdelerinin birebir eşitliği bozuldu.

## 13 — Bozuk TLS el sıkışma girdileri

- Tohum 3913 ile üretilen 10.000 bozuk sunucu iletisi x86_64 ve ARM64 QEMU'da iki derleyicide paniksiz reddedildi. Varyantlar ServerHello, EncryptedExtensions, sertifika listesi ve kesik girdileri kapsar.
- TCP kâhininde yanlış kayıt sürümü açık Türkçe hata, fatal illegal_parameter uyarısı ve TCP kapanışı üretti. Bu tel kapısı önceki bozuk el sıkışma uçuşlarını yeniden sınadı.
- Kayıt başlığının ikinci sürüm baytı mutasyonda denetlenmedi. Sunucu beklediği uyarıyı alamadı ve konuk zaman aşımıyla çıktı.

## 15 — HTTPS indirme hızı

- `make -f tests/drivers/Makefile.drivers dalga39-https-olcum` her iki şifre
  takımında x86_64 ve ARM64 üzerinde C ve öz derleyiciyle 8 MiB indirdi.
  Konak TLS sunucuları yalnız geri döngüdeydi. x86_64 kabuk komutu FAT dosyası
  yazdı. ARM64 ölçüm konuğu aynı TLS kodunu virtio-net TCP üzerinden çalıştırdı.
- Darboğaz sekiz hücrede de AEAD kayıt açmaydı. Süreler ve ölçüm farkları
  [bulgulara](codex39_bulgular.md) kaydedildi.
- TLS doğrulaması sonrası gövde kopyasında 8192. ofsette bir bit döndürüldü.
  İki x86_64 derleyicisinde FAT özeti, iki ARM64 derleyicisinde bayt
  karşılaştırması mutasyonu yakaladı. ARM64 konuk çıkışı 9'du.

## Ara tam takım 15

İlk koşumda ChatGPT köprüsü, `*_test.kem` desenine uyan bulanık test
yardımcısını giriş noktası olan bir program gibi bağlamaya çalıştı. Yardımcı
`tls_bulanik.kem` adını aldı. 10.000 girdiyi içeren çağrı `tls_kripto_test.kem`
içinde çalışmaya devam ediyor. Köprü 225 testi geçti. Yarım kalan koşumun
geçici dizinleri `build/dalga39_kesinti_tanilari/ara15/` altında saklandı.

Tekrar 34 dk 19 sn sürdü. 240 kapının 239’u geçti. Tek kırmızı
`calistir_bm_x86_acilis_suresi` idi. Öz derleyici ölçümünün ilk konak
medyanı 755,7 ms, 1202 sn sonunda 14 başka QEMU ile yapılan tekrarın
medyanı 902,7 ms oldu. Eşik 650 ms idi. Günlük
`build/dalga39_ara_15_tekrar.log`, rapor `build/dalga39_ara_15_rapor.txt`.
İki tanı dizini arşivlendikten sonra disk denetimi sıfır kalıntı bildirdi.

Açılış kapısı üç tekil tekrarda da geçti. C/öz derleyici konak
medyanları sırasıyla 632,5/571,4, 393,7/513,0, 410,8/510,4 ms. Günlükler
`build/dalga39_ara15_acilis_{1,2,3}.log`.

## 16 — ARM64 TLS ve HTTPS

- ARM64 seri kabuğunun `indir` komutu, x86_64 ile ortak TLS 1.3 kayıt ve
  el sıkışma kodunu kullanır. ARM taşıyıcısı VirtIO TCP, VirtIO RNG ve
  PL031 RTC üzerinden çalışır. FAT üzerindeki sistem ve kullanıcı kökleri
  sertifika doğrulamasında kullanılır.
- `dalga39-arm-https-qemu` iki derleyicide yönlendirme, parçalı gzip,
  aralıktan devam, yanlış sertifika adı ve açık `-k` uyarısını sınadı.
  İndirilen üç dosya konak verisiyle birebir eşleşti.
- ARM yönlendirme sınırı beşten dörde indirildiğinde iki derleyicide de
  sunucu altı yerine beş istek aldı. `dalga39-tls-qemu` ve
  `dalga39-kripto-qemu` normal kaynakla geçti.
- 8 MiB ölçüm konuğu üretimdeki ARM taşıyıcısına geçirildi. Dört mimari ve
  derleyici hücresinde iki şifre takımıyla da gövde özeti eşleşti. Sayaç
  çağrısı için kullanılan derleyici dolanma yolu C39-002'de kayıtlı.

## 17 — HTTPS ve sertifikalar kılavuzu

- Yeni bölüm HTTPS indirmeyi, güven deposunu, `tls dene` çıktısını ve
  metin/HTML görüntülemeyi anlatır. Gömülü kılavuz dizini 71 konu içerir.
- Bölümdeki 11 komut `dalga39-https-qemu` ve `dalga39-guven-qemu` kapılarında
  çalışır. x86 kâhini bölümü `kilavuz konu https-ve-sertifikalar` ile de açar.
- Aralık örneğinden `--devam` çıkarıldığında kılavuz denetimi kâhin
  girdileri arasında bulunmayan satırı bildirdi.

## 18 — Teslim doğrulaması

İlk deneme birleşik ARM imajında C39-004 dönüş genişliği farkını
yakaladı. Denemenin günlüğü `build/dalga39_kesinti_tanilari/teslim_abi/`
altında. ChaCha20-Poly1305 çekirdeği açık genişlikli dönüşlerle ayrıldı.
`calistir_baremetal_diff` 42/42, `calistir_kripto_check`, iki derleyicide
8/8 kripto koşum vektörü ve x86_64/ARM64 TLS QEMU kapıları geçti.

Tam takıma bağlı TLS duman testinde şifreli kaydın iç türü mutasyonda
değiştirildi. Her iki derleyicide de ilk AES kayıt vektörü çıkış 6 verdi.

`make -k -j10 --output-sync=target test_tumu_olcum` aynı `b0e9715c`
commit'i üzerinde ardışık iki kez geçti. İlk koşum 27 dk 41 sn, ikinci
koşum 22 dk 51 sn sürdü. İki koşumun da sonucu 240/240, çıkış 0 ve
sıfır geçici dizin. Günlükler `build/dalga39_teslim_{1,2}.log`, raporlar
`build/dalga39_teslim_{1,2}.rapor.txt`.

Dalga kapılarının geçici kaynak değişiklikleri ve gözlenen ayrımlar
[mutasyon envanterinde](codex39_mutasyon.md) yer alır.

## Ek 1 — TLS oturum bileti

- PSK-DHE biletleri `indir` çağrısı süresince doğrulanmış aynı HTTPS kökeninde
  kullanılabilir. Biletin ömrü ve doğrulanan zincirin bitiş zamanı denetlenir.
- `dalga39-psk-qemu` x86_64 ve ARM64'te iki derleyiciyle bilet kullanımını
  OpenSSL `session_reused` alanından doğruladı. x86 kâhini farklı port ve
  `-k` kipinde tam el sıkışma gördü. İndirilen FAT dosyaları birebir eşleşti.
- Biletin saklanması geçici olarak atlandığında dört koşumda da ikinci
  bağlantı tam el sıkışma yaptı.

## Ek 2 — P-256 ECDHE

- İstemci ilk payı X25519 ile gönderir. Sunucu HelloRetryRequest ile
  `secp256r1` seçerse ikinci ClientHello P-256 payını içerir.
- `dalga39-tls-p256-qemu` iki derleyicide x86_64 OpenSSL günlüğündeki
  HelloRetryRequest ve iki ClientHello iletisini ve iki şifre takımında
  HTTP trafiğini doğruladı. ARM64 kabuğu P-256 isteyen yerel sunucuyla
  HTTPS ve FAT denetimlerini geçti. ARM öz derleyicide altı el sıkışma
  içeren örneğin bekleme bütçesi 12 sn'den 45 sn'ye çıktı ve üç kez geçti.
- Grup değişimi geçici olarak bozulduğunda iki x86_64 derleyicisinde de
  OpenSSL uyarı 47 ile el sıkışmayı reddetti.

## Ek 3 — OCSP zımbalama

- TLS istemcisi zımbalanmış OCSP yanıtının DER yapısını ve sertifika
  durumlarını ayrıştırır. `tls dene` durumları sunucu bildirimi olarak
  gösterir. X.509 zinciri kendi doğrulama adımlarından geçer.
- `dalga39-ocsp` iki derleyicide sekiz DER durumunu, `dalga39-ocsp-qemu`
  OpenSSL ile iyi ve iptal edilmiş durumun tanılama çıktısını doğruladı.
  KeyUpdate, TLS 1.2 reddi ve olumsuz el sıkışma kapıları da geçti.
- İptal durumu değiştirildiğinde DER vektörü çıkış 3 verdi. Zımba raporu
  oturumdan çıkarılınca iki QEMU derleyicisinde de beklenen çıktı eksikti.

## Ek 4 — SSH P-256 sunucu anahtarı

- Mevcut `ecdsa-sha2-nistp256` desteği, x86_64 ve ARM64 QEMU'da C ve öz
  derleyiciyle OpenSSH karşısında doğrulandı. Açık anahtar parmak izi ve
  kaydedilmiş anahtar kullanımı sınandı. Aynı uçta değişen anahtar reddedildi.
- ECDSA doğrulamasına verilen özet geçici olarak değiştirildi. Her iki
  mimari ve derleyicide geçerli OpenSSH sunucusuyla el sıkışma imza
  hatası verdi.
- Son dalda `test-drivers` ve `lint` kapıları da geçti.
