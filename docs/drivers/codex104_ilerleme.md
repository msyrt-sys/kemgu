# Dalga 104 ilerleme notu

25 Aralık 2026, H6 ve H7. Başlangıç 20.14, dal `codex/dalga104`. Taban `origin/codex/dalga103` (c3e01a04), görev a9c84cf8. İlk birleştirme `origin/h4/varsayilan` (6aeb7eba) ile 3bdb1e6a oldu. Görev dosyası değişmedi.

## A — Ayarlar ve kilit

- Ortak VFS kayıt doğrulaması, kullanıcıya özel dosya, tuş düzeni, kilit ve deneme sınırı. ARM ayar dizinini etkin kökte bağlıyor. GOP, x86 güç ve aygıt çağrıları desteklenmediğinde -95 dönüyor.
- `make -j2 calistir_kem_os_arm` ve ARM ayar deneyi birlikte 38 sn. x86 başlangıç nesneleri hazırlandıktan sonra aynı senaryo iki mimaride 22 sn. İkinci açılışta açık tema, US, UTC+03.00 ve sağa taşınan Ayarlar penceresi PSF hücrelerinde doğrulandı. İki sistem.cfg bayt bayt aynı.
- Geçici ARM çekirdeğinde FAT yazma aşamaları 0 ve 1 sonrasında eski, 2 ve 3 sonrasında yeni kayıt okundu. Her kesintide yeniden açılış, FSCK, dosya içeriği ve FAT sayaçları denetlendi. İlk ölçüm PL011 satır sonunda CR beklediği için durdu. Ham çıktı LF, betik düzeltildi.

- Kesinti ve sabotaj 91 sn. Temiz ELF 0 döndü. Geçersiz ekran süresi kabulünde 7, kilit kipinde 4 ve ayar yazma engelinde 9 döndü.

## Kapı seçimi

`python3 -B tools/kapi/kapi_secici.py --taban origin/codex/dalga103` sonucu `test_tumu`. Son paralel koşum talimatı gereği bu seçimi yürüten `test_secili` ve bütün toplu takımlar kapalı. Teslim takımı entegrasyonda.

## B — Masaüstü

- KEMINST işaretli ESP ve RAMFB ile girişten sonra ELF kendiliğinden başladı. Kilit, yanlış parola, doğru parola ve Esc ile seri kabuk, aynı diskte RAMFB olmadan giriş geçti. Dalga 100 terminal ve pencere yordamları ARM virtio girdisiyle geçti. Meta tuşlarına Set 1 dönüşümü eklendi.
- İlk denemede tuş, olay kuyruğu açılmadan gitti. SVC 66 bekleniyor. İlk kullanımda bir sayfa daha ayrıldığı için dalga 103'teki on ısınma turundan sonra ölçüldü. `oturum104.py` üç senaryoda 7 sn, 100 tur boyunca 2.633 boş çerçeve. Her çıkıştan sonra 3.584.
- RAMFB'ye özgü uygulama kodundan silinen satır 0. Dalga 100 parlaklık ve dalga 102 kabuk betiği eşliği açık. Kurulum komutları hedefinin depodaki adı `kurulum_komutlari`.

## C — Soketler ve programlar

- Aynı QEMU kullanıcı ağı betiğinde DNS yerel adı, iki yerel ping, nc ile dokuz bayt, HTTP GET ve sunucu 200 yanıtı. ARM 7 sn, x86 ilk derleme dahil 54 sn. İki yerel sunucu yalnız 127.0.0.1'e bağlanıyor. ARM'da her turda QMP üzerinden 0 → 2 → 0 açık soket ve aynı portlara yeniden bağlanma, 100 tur. İlk denemelerde nc'nin açık kalan girdisi ve kısmi hazır işareti düzeltildi.
- İki mimaride ELF önbelleği 189 sn. Etkileşimli altı programın tuş ve fareleri, arka plandaki iki programın sinyal ve UDP girdileri betikten geliyor. İlk ARM tablet ölçümünde sol üst köşeye hareketin yatay farkı sıfırdı. İki eksen ayrı bildirilebildiğinden son SYN_REPORT konumu korunuyor. x86 ilk 60 ms zaman aşımı sınamasının sonunu beklemeden fare gönderildiğinde çıkış 2 oluyordu. Şimdi hem hazır satırı hem bekleme durumu aranıyor.
- Kurulum komutları ve kılavuz birleşik ilk koşusu 361 sn. Kurulum geçti, kılavuz dizini eski bulundu. Son üretilen dosyalar adımında yenilenecek.

### B ve C ek denetimleri

- Parlaklık engeli kapandı. x86 kodu incelendiğinde arka ışığı değil RGB kanal değerlerini değiştirdiği görüldü. Aynı oran denetimi ve kanal hesabı RAMFB satır, dikdörtgen, hücre ve temizleme yollarında kullanıldı. İki açılışta %75, 60 ve 5 saniye, tekrar hızı, gölge pikselleri, boşta kararma ve uyandırma geçti. Bu değişiklikten sonra da Dalga 102 betik senaryosu eski yolu gerektiriyor.
- `make -j1 D84_ARM_HAZIR=1 program103_iki_mimari` ilk karşılaştırmada 290 sn ve 72/74. Yeni TCP soketi, NIC kapalıyken halka ayrılmamasına rağmen açılıyordu. `soketdeney --yardim` ARM'da bağlanırken 3, x86'da açarken 2 döndü. Tamponu olmayan ARM TCP soketi de artık açılışta -105 dönüyor. Beklenen çıkış 2 olarak sabitlendi. D84 hazır bayrağı yalnız aynı kaynaktan `calistir_kem_os_arm` geçtikten sonra kullanıldı.

## D — Süreçler

Üç taşıma ayrı işlendi. Her satırdaki süre aynı make çağrısının toplamıdır. Ortak komut `make -j2 --output-sync=target -k calistir_arm_surec103 calistir_bm_x86_surec_abi` ve aşağıdaki ek hedefler. ARM hedefi `calistir_kem_os_arm` çekirdeğini yeniden üretti.

| Taşıma | Ek kapılar | Sonuç |
| --- | --- | --- |
| Canlı kayıt ve PID araması | `calistir_bm_x86_cok_surec_arka` | 169 sn, geçti |
| Hazır maske seçimi | `calistir_bm_arm_es101 calistir_bm_x86_smp_surec_hesap` | 185 sn, geçti |
| Kuyruk kilidi altında son CPU ve çalışma durumu | `calistir_bm_arm_es101 calistir_bm_x86_smp_surec_hesap` | 173 sn, geçti |

İlk ölçümde havuz daha kurulmadan sayaç okundu ve eksi çerçeve görüldü. İki mimaride de ölçümden önce `echo hazir` çalıştırıldı. İlk iki deneme örneği tabloda yok. Her örnekte tek canlı iş ve çıkıştan sonra başlangıçtaki boş çerçeve sayısına dönüş denetleniyor.

## E — Son doğrulama ve teslim

- İşaretsiz bir FAT üzerindeki `/ayarlar` dizini tek başına kurulu disk sayılınca `calistir_arm_masa_eslik` ve `calistir_arm_masa103` bozuldu. İlki çözünürlük, ikincisi silme onayı farkını yakaladı. Artık tek bir KEMINST işaretli ESP gerekiyor. İki eski test değişmeden geçti. Kurulu disk deneyi iki mimaride yönetici girişiyle tekrarlandı. Kişisel `/sistem/masa-0` baytları 3 ve 1, ortak klavye tr-q, saat farkı +03.00. Pencerede US ve açık tema geri geldi. Kopya, taşıma, çöpe atma, UTF-8 düzenleme ve PNG/JPEG denetimleri de geçti.
- Beş yeni kapı var. Önceden derlenmiş çekirdek ve ELF önbelleğiyle `calistir_arm_oturum104` 17 sn, `calistir_ayar104` 18 sn, `calistir_ag104` 12 sn. Toplam 47 sn. Bu üçünün sınıfı, bellek bütçesi ve haritası kayıtlı. Geniş takımda `calistir_arm_sabotaj104` 176 sn ve `olcum104_iki_mimari` 30 sn. Sınıf ve bellek doğrulayıcıları yalnız kısa takımın kapılarını kabul ediyor. Geniş betikler ilgili kısa kapılarla haritalandı. QEMU bulunmayan PATH ile beşinde de ATLANDI görüldü.
- `tests/qemu/sabotaj104.py` dört kesintide eski, eski, yeni, yeni kaydı okudu. Dokuz ayrı bozulma yakalandı. Parlaklık 12, ekran süresi 7, kilit 4, ayar yazma 9, port 8, soket iadesi 13, Meta 14, tablet 5 çıkışı verdi. Otomatik başlatma kaldırılınca masaüstü yerine seri istem geldi. Süreç ortaklaştırması için ayrı bir sabotaj eklenmedi.
- `program103_iki_mimari` ikinci ölçümü 310 sn, 73/74. Tek farkın iki ham satırı ve her eski fark için girdi bulgular dosyasında. `calistir_arm_sabotaj103` 137 sn, `calistir_bm_arm_gorev_bellek` 60 sn, `calistir_arm_masa100` 7 sn. Hepsi geçti.
- Son birleşik hedefli tekrar 109 sn. `make -j1 -k calistir_kem_os_arm calistir_arm_surec103 calistir_arm_masa103 calistir_arm_masa_eslik calistir_arm_masa102 calistir_ayar104 calistir_arm_oturum104 calistir_ag104` geçti. Ağda iki sunucudan 200 yanıtı ve 100 turda 0 → 2 → 0 soket.
- x86 kapıları geçti. `calistir_kabuk102` 50 sn. `calistir_x86_` önekli kabuk100 20 sn, masa100 72 sn, pencere100 23 sn, ayar100 20 sn, klavye100 11 sn ve gop100 23 sn.
- `kurulum_komutlari` temiz kopyada ARM için 3 örnek ve 7 ortak komut, x86 için 78 ve 178 komut doğruladı. Üretimden sonra `calistir_kilavuz` ilk imajdaki 130 konuyu ikinci imajın 141 konusuyla karşılaştırdı ve durdu. İlk beklenen liste artık yalın imajı kuran sözlükten geliyor. Eksik araç ve takma ad kontrolleri genişletildi. Tekrar 47 sn, iki imajda 35 komut ve yanıt, 4 kabuk hatası, 15 program hatası ve 9 olumlu örnek geçti.
- `make -j1 uretilenler_yenile` son aşamada dört dosyayı yeniledi. Kişisel kaydın kılavuzdaki konumu netleştirilince iki kılavuz çıktısı yeniden üretildi. Son `calistir_kilavuz` 70 sn. `make -j1 -k calistir_kapi_butcesi calistir_kapi_kayit calistir_uretilenler calistir_chatgpt_kopru lint` 64 sn, geçti. Kayıt denetimi 864 kapı, köprü kart ve 322 test.
- Kapanışta `git fetch origin` ve sırasıyla `origin/main`, `origin/codex/dalga103`, `origin/h4/varsayilan` birleştirmeleri güncel. Ana dal 89cb5b82. Görevin genişletilmiş çalışma alanında çekirdeğin mevcut çıplak işlev ve güvensiz erişim desenleri kullanıldı. Yeni kesme işleyicisi veya dil özelliği yok.
- 21.01, yaklaşık 47 dakika. B'de kabuk betiği eşliği ve D'de fiziksel iş kayıtları açık. Bu nedenle koşullu ek havuza geçilmedi. A, C ve E hedefli denetimlerden geçti. Tam takımlar entegrasyona bırakıldı.
