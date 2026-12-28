# Dalga 140 · Kullanıcı adreslerinin ömrü

Aşağıdaki konumlar `0dd69106` kaynaklarına aittir. [Konum listesi](codex140_adres.tsv) uygulama, işlev ve satır gösterir. Listeyi üretmek için depo kökünde şu komut çalışır.

```sh
python3 -B tools/kapi/konak.py konak tests/qemu tests/drivers/uart tests/drivers/disk tests/drivers/ag tools tools/codex -- tests/drivers/omur140/adres.py
```

`kag_ayir` doğrudan `malloc` çağırır. Bu alanlar, çağıranın yığını ve sabitler bölge kopyasına katılmaz. Bölgedeki metni tutan bir alanın tipi `metin` olduğunda yürüyücü değeri taşıyabilir. Adresi `tam64` olarak tutan alan için aynı güvence yoktur. Tabloda “geçer” sonraki döngü turunda da kullanıldığını belirtir. Çekirdek açısından okuma, yazma ve bekleme arayüzleri eşzamanlıdır. Çağrı sürerken aynı kullanıcı iş parçacığı tahliye yapamaz.

| İş ve kaynak | Alınan adres ve son kullanım | Tahliye sınırı |
|---|---|---|
| Masaüstü, `masaustu.kem:303,1196,3097–3099,8024,8084–8092,9638` | Glif, hasar, sunum, kayıt, pano ve olay alanları ayrı tahsis. Piksel satırı ve olay tamponu çağrı dönünce tekrar kullanılır. | Geçer, sabit tahsis. |
| Masaüstü, `masaustu.kem:427–428,9684` | `&ic` → `baglam` bütün `masa_yurut` boyunca dış çağrının yığınında. Çizici içindeki dizileri de buradan görür. Duvar, belge ve arama işlemlerinde de tür silen geri çağrılar var. | Bağlam geçer. İçerideki bütün köklerin izlenmesi bu deneyle kanıtlanmadı. |
| Terminal, `masaustu.kem:606,624,731–736,941` | Betik yazımı ve komut argümanlarının metin adresleri. Çocuk başlatılırken argümanlar kopyalanır. | Geçmez. Çocuğun boru tanıtıcıları tutulur. |
| Terminal, `masaustu.kem:756,868–918,959` | Kuyruk ve çalışma dizini için ayrı tamponlar. `MasaSatirIslem` yığın adresi yalnız geri çağrıda, düzen ve oturum bölgelerinin sayısal adresleri yenilemeye kadar kullanılır. | Tampon ve bölge başlıkları geçer. Elle seçilen bölge ve içindeki değerlerin ömrü ayrı. |
| Düzenleyici, `duzenle.kem:86,95,108,225–227` | Sabit argv'den yol. 16 KiB giriş, dosya ve çizim tamponundaki `sis_dize` görünümleri o satırın `sis_hucre` çağrısında okunur. | Tampon geçer, satır görünümü geçmez. |
| Bağımsız Dosyalar, `dosyalar.kem:10–17,42,388–406` | `ge_kes` ad başına NUL sonlu ayrı tahsis döndürür. Dizin tamponundaki ad kopyalanır. Eski liste değişince önceki adın `malloc` alanı geri verilmez. | Ayrı tahsisler geçer. Tahliye bunları toplayamaz. |
| Dosyalar, `dosyalar.kem:135–146,224–225,263–269` | Argüman vektörüne yol ile sabit seçenek yazılır. `sis_onplan_baslat` sonrasında aynı bellek bekleme sonucuna ayrılır. `GePencere` işaretçisi `pnc_satir` çağrısı boyunca kullanılır. | Metin ve çizim adresleri geçmez. Tampon kalıcıdır. |
| Masaüstü Dosyalar, `masaustu.kem:3597–3626,5480–5484,5778–5780` | Dizin, bölüm ve sürükleme yolları için ayrı bölgeler. Yığındaki kayıtlar yalnız eşzamanlı geri çağrıda okunur. | Bölge adresleri geçer. Dizin değişirken veya pencere kapanırken serbest bırakılır. |
| İzleyici, `masaustu.kem:4494–4510,4531–4534,6802–6875,9456` | Yazı çiziminde `MasaGeciciCizim` adresi yalnız çağrı boyunca geçerli. Sistem ve PID tamponu her ölçümde yeniden doldurulur. Tek pencere kipinde dış `IzlemePencere` adresi de sayıya çevrilir. | Çizim kaydı geçmez. Sistem tamponu ve tek pencere bağlamı geçer. |
| Tarayıcı, `masaustu.kem:3927–3956,4101–4106,4381–4385,4537–4546,7607` | Sekme, geçmiş, URL ve çerez görünümleri sabit web alanına dayanır. Çerez ve gövdenin metin adresleri yazma sırasında alınır. Sayfa ve plan kendi bölgesinde kalır. | Sayfa, plan ve web alanı geçer. Yazma adresleri geçmez. |
| nc, `nc.kem:14–62,77–80` | 9.000 baytlık alanın giriş, çıkış, uç, bekleme ve tuş dilimleri. Kısa yazım sonrası konum tutulur. Hata metni yalnız `sis_yaz` süresince kullanılır. | Dilimler geçer, hata adresi geçmez. |
| SSH yönlendirme, `kem_ssh_ulasim.kem:414,421,455–490` ve `kem_ssh_yon.kem:58–92,118–135` | Paket tamponu ve 96 baytlık bekleme alanı bağlantı ömürlüdür. Genel bölge başı ve blok adresi her paketten önce alınır. Nesil aynıysa o turda geri sarılır. | Tamponlar geçer. Geri sarma noktası sonraki turda kullanılmaz. Elle geri sarma yalnız genel bölgeyi kapsar. |
| Sunucu, `sunucu.kem:25–26,153–166,311,318,359–361,380` | Sekiz istemcinin okuma, liste, PUT ve gzip adresleri tek sabit tahsisin dilimleridir. Başlık ayrıştırmada giriş görünümü yalnız o satır boyunca kullanılır. | Dilimler geçer. `s.veri` yalnız bu dilimleri veya sıfırı saklayabilir. |
| Sunucu, `sunucu.kem:58–62,348–355` | Günlük metni doğrudan yazılır. Başlık `s.ust` alanında metindir. Kısmi gönderimde bir sonraki çağrı adresi yeniden çıkarır. | Ham başlık adresi geçmez, gönderilen bayt sayısı geçer. |

Uygulama kaynaklarında `sis_dizi_adres` çağrısı bulunmadı. Konum listesi sözcük taramasıdır. Yabancı işlevleri, örtük kopyaları ve takma ad zincirlerini kendiliğinden ispatlamaz. Kapı sunucudaki iki kısa ömürlü kullanımın biçimini, kalıcı veri alanına yapılan atamaları ve yeni açık işaretçi dönüşümlerini ayrıca sınar.
