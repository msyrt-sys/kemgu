# Dalga 191 ilerlemesi

29 Aralık 2026, TSİ 23.00. Taban `entegre/paket117` (20d7ae3a3),
görev 75362f5cb, dal `codex/dalga191`. Son koşum talimatına göre
`src/` ve `selfhost/` değişmedi. Bölümlerde seçicinin listesini
`python3 -B tools/kapi/kapi_secici.py --taban entegre/paket117` ile okudum.
Tam, geniş ve dayanıklılık takımları kapsam dışı.

1. **23.03 · İşlemler.** C191-001 ve C191-002 nedeniyle yeni yerleşik
   desteği engelli. Kullanıcı işlevleriyle dokuz denetimli örnek
   `calistir_vektor191` ve `dogrula.sh` ile geçti. Tablo üst sınırını
   17 yapmak ve 1. biti 0'a yazmak ayrı ayrı çıkış 1, yarıları takas
   etmek çıkış 6 verdi. SIMD LLVM kapısı 5/5. İlk kayıtta Git'e
   alınmamış yollar ölü satır sayıldı. Seçim sekiz kapı.
   Yolları ekledikten sonra kayıt denetimi geçti (995 kapı).

2. **23.08 · Matris.** 486 dönüşüm, 66 karıştırma (55'inde yarılar),
   6 maske boyu ve 1 bayt tablosu. Her şekil için 100.000 rastgele vektör
   ve ek uçlar, ARM64'te -O0 ve -O2 geçti. İkinci şeridi ilkinden alınca
   `cevir_0_2_1 tur=-16 şerit=1` ile çıkış 1. x86_64 için iki nesne
   derlendi. qemu-user yok. Kâhin işlevlerini ayrı derleterek kapı süresi
   46,67 saniyeden 20,75 saniyeye indi. Seçim dokuz kapı.

3. **23.09 · Makine kodu.** İki hedefte onar gövde, clang 18.1.3 -O2.
   Değişken şerit okuma yerine 16 sabit seçim ve maske için ağırlıklı
   toplam kullanıldı. Döngülü tablo bozması ARM64'te b.ne, x86_64'te
   jmp nedeniyle reddedildi. İşlev kapısı 21,40 saniyede geçti. Tablo ve
   maske için birkaç komut hedefi açık. Seçim dokuz kapı.

4. **23.11 · Tip ve sınır.** 11 tek değişiklikli ret ve 11 karşı örnek
   hem --check hem --llvm ile geçti. V001, V002, V009, T001, E004,
   CT002 ve CT003 kodları birebir okundu. Şerit -1/4 ve kaydırma -1/32
   iki kipte beklenen sekiz paniği verdi. Geçersiz dört sabit seçim
   üreteçte reddedildi. Yeni yerleşikler için derleyici içi tanı
   sabotajı uygulanamadı. Seçim dokuz kapı.

5. **23.15 · Tarama.** Beş desen × 513 uzunluk × dört iş, 65.536 süzme
   maskesi ve UTF-8 örneği iki kipte geçti. A, devam baytı, ters eğik çizgi
   ve dört şeritlik kaydırma bozmalarının dördü çıkış 1 verdi. Sonuncuda
   uzunluk aynı kaldı, bayt karşılaştırması yakaladı. CPU 0 medyanında
   SIMD C'ye göre bayt %86,3, UTF-8 %107,2, JSON %96,8, süzme %34,5.
   Süzme hedefin altında. Seçim dokuz kapı.

## Ek deneyler ve kapanış

Görevde ayrı ek havuz listesi yoktu. QEMU kullanıcı kipi bulunmadığından
aynı 559 şekli mevcut PVH açılışıyla iki kez çalıştırdım. İlk -O0 bağlantısında
kdl.kopya için memcpy eksikti. Konuk kâhinine ekledim. Disksiz ve ağsız
x86_64 TCG koşusu -O0 ile 221,28 sn, -O2 ile 195,41 sn sürdü, ikisi de
çıkış 85. Küçük konukta 15. dizini 14'e bozma çıkış 3, geri dönüş 85.
Yeni kâhin ve dört tarama ayrıca ARM64 ASan/UBSan altında geçti.

`python3 -B tests/vektor191/yerlesik.py` doğrudan destek ölçümüdür.
12 şekilden 2 kabul, 3 E002, 7 T002, çıkış 1. Eksikler C191-001…004
olarak bulgular belgesinde. Gölgelenebilir kullanıcı işlevleri sınandı.
Derleyici değişikliği, ona bağlı yeni tanılar, altın korpusa yeni dil
örnekleri ve dil tanımında yeni destek ilanı yapılmadı.

| Kapı | Sonuç | Süre (sn) |
|---|---|---:|
| calistir_vektor191 | geçti, iki kip ve dört tarama | 36 |
| calistir_codegen_bootstrap | 374.905 IR satırı, 754 dosya | 13 |
| calistir_altin_cikti | 4541 satır, fark yok | 4 |
| calistir_altin_sonuc | 4012 satır, 5 + 7 bozma | 83 |
| calistir_asan_matris | 16/16 | 10 |
| calistir_dil_tanimi | 40 kural, 146 doğrulama | 9 |
| calistir_kabul155 | geçti | 3 |
| calistir_sabotaj158 | 848 kayıt, 124 çözülemedi, 0 hata | 2 |
| calistir_kapi_kayit | 995 kayıt | 2 |
| calistir_kapi178 | geçti | 2 |
| calistir_kapi_kapsam | 631/631 | 2 |
| calistir_kapi_butcesi | 58 test, 1 atlama (shellcheck yok) | 7 |
| calistir_uretilenler | 65 güncel | 8 |
| calistir_belge_baglari | 150 belge | 2 |
| calistir_belge154 | geçti | 6 |
| calistir_tarif_tasinabilir | 158 dosya | <1 |
| calistir_chatgpt_kopru | kart + 322 test | 75 |
| lint | geçti | 10 |

Paralel koşum ekine göre bölüm aralarında bölüm kapılarını çalıştırdım.
İlk seçici denetimi bekleyen yüzey haritası yüzünden kırmızıydı.
Sonda `make -j2 uretilenler_yenile` yalnız yüzey haritasında 417 → 418
değişikliğini üretti. `make -j2 test_secili TABAN=entegre/paket117`
kapanışta bir kez çalıştı. Dokuz hedef 384 saniyede geçti. Alt yapım
-j2 iş sunucusunu yeniden kurduğunu bildirdi. Seçici ve üretilenler
yeşil. Yasaklı takımlar çalıştırılmadı. `lint` için kökle sürücü
Makefile'ı birlikte açıldı. Envanter aracı yalnız kök ve belgeler
altındaki Markdown'ı saydığından bu dalganın belge listesi başlıkla sınırlı.

23.30 TSİ, yaklaşık 30 dakika. Görev commit'inden itibaren 17 yol,
kapsam dışı 0. Derleyici kaynağı ve görev metni aynı kaldı. Dal değişimi,
birleştirme, rebase, push ve PR yapılmadı.
