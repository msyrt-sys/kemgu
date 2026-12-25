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
