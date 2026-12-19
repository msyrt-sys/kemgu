# Dalga 61 · Okuyucu T3

19 Aralık, Spark, aarch64, başlangıç 10.12 TSİ. C ve self-host
derleyiciler, QEMU x86_64 TCG. Kök dal codex/dalga61.
Görevdeki 1–10 aynı numaradadır. 11 ve 12 içindeki teslim işlerini
17 bölüme tamamlamak için ayrı denetledim. Üç ek görevden sonra
iki ardışık teslim takımı çalıştırdım.

## 1 · Stil kaynakları · 10.16 TSİ

81 Python türetimi × 13 alan, C ve self-host eşit. Önem puanı sıfırlanınca çıkış 3. Köprü kart + 262 geçti.

## 2 · Harici stil · 10.19 TSİ

Üç istek, toplam 768 bayt, mevcut 10 sn soket okuma sınırı. İki QEMU ve T2 masa testi geçti. Yerel sunucu 4 istek, ekranda 5 tanı ve iki yazı rengi. Port eşitliği kaldırıldığında çıkış 1. Köprü 263, iki envanter geçti.

## 3 · Stil dayanıklılığı · 10.21 TSİ

61003 tohumu, 5.000 belge, büyük gövde ve binlerce kural. İç içe at kuralları sayılıyor. Sayacı sıfırlamak çıkış 3. İki derleyici ve köprü 264 geçti.

## 4 · Form alanları · 10.23 TSİ

10 alan, odak, etiket, imleç, silme, seçim ve sınır testleri. Yıldız yerine A yazdırma çıkış 6. Parola DOM dökümünde maskeli. İki derleyici, envanter ve köprü 265 geçti. Seri çıktı ve ekran bölüm 6 kapsamında.

## 5 · Form gönderimi · 10.26 TSİ

Python urlencode ve iki QEMU ile gerçek GET ve POST, HTTP onayı ve iptali, parola yasağı geçti. Esc bulgusu düzeltildi. HTTP parola koruması kaldırılınca çıkış 6. Köprü 266, kılavuz 111 konu ve envanter geçti.

## Ara tam takım 5

Spark, 611c2b93, 10.26–10.50 TSİ, 23 dk 58 sn, 265 kapı.
`make -k -j10 --output-sync=target test_tumu_olcum`, make ve tee 0.
Kart + 266 test, T3 5/5. Geçici dizin 0 → 0. 18 ATLANDI satırı
(12 artımlı derleme, 5 düşük RAM, 1 açıklama). ARM ağ, x86 boru ve çekirdek önbelleği süre uyarıları var. Tavanlar değişmedi.

## 6 · Etkileşim · 10.53 TSİ

QMP ekranında etiket tıklaması, Tab, Shift+Tab, düzenleme, kutu, liste ve Enter iki derleyicide geçti. Parola seri çıktıda yok. İmleç konumunu sola kaydırmak çıkış 2. Köprü 267. Kılavuz ve yardım güncel.

## 7 · Resim indirme ve çizim · 10.55 TSİ

3 istek, toplam 16 KiB ve her resimde 16.384 piksel. QMP 105×32 alanı, üç alternatif metin ve sunucu günlüğü C/self geçti. İlk payda mutasyonu sessizdi, güçlendirilmiş test çıkış 5. Envanter ve köprü 268 geçti.

## 8 · Bozuk resimler · 10.57 TSİ

61008 tohumu ile 2.000 dosya, kesik PNG önekleri, geçerli CRC ile bozuk sıkıştırma, dev IHDR ve bitmeyen parça. İki ikili 64 MiB sınırla 2000 yazdı. Tepe RSS 2108/2116 KiB. Piksel çarpımını yok sayma çıkış 3. Köprü 269 geçti.

## 9 · Oturum çerezleri · 11.01 TSİ

İki QEMU konuğunda sunucu GET başlıklarını, Path ve Secure ayrımını doğruladı. Gönderim kapısı tekrar geçti. Secure denetimini yok sayma çıkış 3. Envanter ve köprü 270 geçti. Sınır olarak çerezler yalnız ilk üst düzey isteğe eklenir.

## 10 · Parça ve arama · 11.03 TSİ

İki QEMU konuğunda tek ağ isteğiyle #orta, Ctrl+F izmir → İzmir ve bulunamayan sözcük geçti. Harf katlaması iptal edilince çıkış 2. Envanter 22, köprü 271, lint geçti. Kılavuz, yardım ve görev dosyası için değişmezlik kaydı güncellendi.

## Ara tam takım 10

Spark, bc401194, 11.03–11.26 TSİ, 23 dk 06 sn, 264 kapı.
`make -k -j10 --output-sync=target test_tumu_olcum`, make ve tee 0.
Kart + 271 test, T3 10/10. Geçici dizin 0 → 0. 18 ATLANDI satırı
(12 artımlı derleme, 5 düşük RAM, 1 açıklama). ARM ağ, x86 boru ve çekirdek önbelleği süre uyarıları iki ara koşuda da görüldü.

## 11 · Sıfır tavan · 11.27 TSİ

İki lexer 22 tarayıcı dosyasında 0 blok buldu. Envanteri çift yönlü karşılaştırdım. Çerez tavanını 1 yapma mutasyonu reddedildi. T1–T3 belge tabloları ve kılavuz geçti.

## 12 · Bütçe ve sınır ilişkileri · 11.29 TSİ

Tablolar, 22.844 bayt azami paket, arama belleği, resim ve seçim sınırları denetlendi. Bir fazla seçenek kabul edilince çıkış 2. Köprü 272 geçti.

## 13 · Mimari ve güvenlik belgesi · 11.29 TSİ

T3 kullanım, mimari, sınırlar, güvenlik ve eksikler yazıldı. Dört görsel bağlantısı denetlendi. Var olmayan örnek adı belge kapısını kırdı.

## 14 · Birleşik kâhin · 11.32 TSİ

test-dalga61, 11 çift derleyici testi, envanter ve 6×2 QEMU koşusu geçti. Self-host gezinme satırı çıkartılmış log reddedildi. 2034 kaynaklı kapı haritası geçti.

## 15 · Yük taraması · 11.54 TSİ

CPU 0 ve 1, iki ek TCG konuğu, %100 doluluk. 24/24 geçti. QEMU 412,50 sn. Yinelenen stil başarı satırıyla denetim reddetti. Kapı süreleri bulgu dosyasında.

## Ara tam takım 15

Spark, d889dcea, 11.54–12.17 TSİ, 22 dk 48 sn, 264 kapı.
`make -k -j10 --output-sync=target test_tumu_olcum`, make ve tee 0.
Kart + 272 test, T3 11/11. Geçici dizin 0 → 0. 18 ATLANDI satırı
(12 artımlı derleme, 5 düşük RAM, 1 açıklama). ARM ağ, x86 boru ve çekirdek önbelleği süre uyarıları. 24 kapılık yük koşusundan sonraki ilk tam takım.

## 16 · Tekrar üretim · 12.18 TSİ

81 TSV satırı ve dört PNG örneği yeniden üretildi. Mavi kanalı bir azaltmak envanter kapısında PNG uyuşmazlığı verdi. Geri alımın ardından kapı geçti.

## 17 · Teslim denetimi · 12.18 TSİ

Ara 15 günlüğü geçti. T3 stil satırı çıkartılınca çıkış 1. Diğer kapıların çalıştırdığı 25 doğrulama köprü sayısına eklenmiyor. Lint ve kapsam denetimi geçti. Ek havuzdan sonra iki teslim koşusu ve draft PR.

## Ek 1 · PSF · 12.20 TSİ

Kalın, eğik ve ikisi birlikte. İki QEMU ekranında 56×50 piksel bağımsız PSF hesabıyla aynı. Eğimi sıfırlamak QMP piksel karşılaştırmasını kırdı. Geri alım sonrası C QEMU tekrar geçti.

## Ek 2 · Geniş sayfa · 12.23 TSİ

Sağ ve Sol QMP pikselleri iki derleyicide geçti. Örnekte 136 glifin 12 tanesine gidildi. İlk bandı sıfırlama çıkış 2. Köprü 273, lint ve envanter geçti. Zemin listesi hâlâ tümüyle dolaşılır.

## Ek 3 · Yer imleri · 12.28 TSİ

Ortak yer imi dosyasını kullandım. İki QEMU konuğunda Ctrl+D, yineleme, yeniden açma ve Ctrl+B geçti. FAT okuması kayıt içeriğini ve bozuk dosyaya yazılmadığını doğruladı. NUL denetimini kaldıran mutasyonda beklenen hata mesajı görülmedi. Geri alımda 12 örnek, 20 QEMU ve envanter, toplam 15 kapı geçti. QEMU eklerini ayrı hedefe böldüm.

## Teslim öncesi · Pencere ve geçmiş · 12.32 TSİ

Alt+Sol ile boş form, Alt+Sağ ile GET ve yeni pencerede çerezsiz istek iki derleyicide geçti. test-dalga61 15/15, lint 0. Bozuk kayıt senaryosunun self-host satırı çıkartılınca eksik kapı reddedildi. Sekiz PNG bağlantısı doğrulandı.

## Teslim yük taraması · 12.53 TSİ

26/26 geçti. Yük altında iki derleyicinin ana QEMU kapısı 449,57 sn, ek kapısı 217,49 sn. Önceki T1, T2 ve Dalga 43 tarayıcı kapıları da geçti.

## Ardışık teslim takımları

Spark, 27a34bac. Her koşudan önce geçici dosya ve dizinler temizlendi.
Her iki koşuda `make -k -j10 --output-sync=target test_tumu_olcum`
yerel çalıştı. make ve tee çıkış kodları 0.

| Koşu | Saat (TSİ) | Süre | Kapı | Köprü | T3 | Geçici dizin |
|---|---|---|---:|---:|---:|---|
| 1 | 12.53–13.16 | 23 dk 01 sn | 264 | 273 | 12/12 | 0 → 0 |
| 2 | 13.16–13.39 | 22 dk 41 sn | 264 | 273 | 12/12 | 0 → 0 |

`python3 -B tests/drivers/tarayici/teslim.py build/d61/son1.log build/d61/son2.log`
iki günlükte her T3 testinin tam bir kez geçtiğini doğruladı.
T3 dışındaki atlama ve süre uyarılarının ayrıntıları
[bulgular](codex61_bulgular.md) içinde.
