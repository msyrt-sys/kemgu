# Dalga 249 ilerlemesi

30 Aralık 2026, TSİ. Görev 99e128891, öncesi 3043b446a. Tek QEMU,
make -j1, elle çalıştırılan programlar sinirli.sh altında. Paralel ek gereği
tam, geniş ve dayanıklılık takımları kapalı. Seçicinin çıktısı önce
çalıştırmadan incelendi.

- 17.51 · 1. Eksik altı x86 nesnesini derledim. İlk boru hattı deneyi
  Python HTTPResponse tamponunun artan baytları atmasıyla durdu. Tek
  okuyucu ile 3 koşu geçti. TCG ortancaları sayfa 407679, dosya 10560534,
  ardışık 192911, 32 açık bağda istemci 60095 komut/istek. Kullanıcı
  memcpy girişleri 127, 923, 126,25 ve 34. QMP 32, eş 32. Durum,
  uzunluk, kapanış ve gövde bozmalarının dördü de kırmızı. Sekiz mikro
  pencere geçti. Seçici test_tumu önerdi, çalıştırılmadı.
- 17.53 · 2. İlk satır 11022 → 4117, üç alan 37073 → 13401. Üretimde
  iç içe gruplama 3953 → 3933 ile elendi, tek biriktirici 3533.
  Mikro 7 sn, QEMU 14 sn, istemci 46968 ve 17 kopya. http_test geçti.
  Bozmalar sırayla 11–18, sağlam 0. Seçici test_tumu.
- 17.54 · 3. Düz yolda 11038 → 1664 komut. Sayfa 91 → 78, dosya
  892 → 877 memcpy. Yüzde ve yüksek baytlar eski çözücüde. Sınırlar ve
  hata sırası için 19–25 kırmızı, http_test yeşil. Mikro 6 sn, QEMU
  18 sn. Seçici test_tumu.
- 17.55 · 4. Connection tek geçişte 5079 → 4240. Aynı TCP'de sayfa,
  dosya, art arda sekiz sayfa, son sayfa ve EOF doğrulandı. Mikro 6 sn,
  QEMU 17 sn. İki yerde eşleşen kırpma bozması tekilleştirildi. Sağlam
  çıkış 0 ve yirmi bozmada 11–30. Seçici test_tumu.
- 17.57 · 5. Üretim hs_iste, hs_yanit_tur ve hs_aralik_yanit ile
  100000 parçalı girdi. Taban ve yeni 9562916 baytta aynı. 58414
  bozuk, 14582 eksik, 14086 tam 200. Yalnız yeni tarafta kapanış
  bilgisini silince 4307 fark. Üç derleme 2,5 sn. Seçici test_tumu.
- 17.58 · 6. calistir_http249 önbellekle 19,73 sn. Gerçek konuğa
  CR ile LF arasında durup hs_iste girişini gördükten sonra iki istek
  verildi. İlk yanıt 200, çift Host 400 ve EOF. Genişletilen kapı
  18,81 sn. 28 sayaç bozması ve üç taban ölçümü reddedildi.
  Seçici test_tumu. Kayıt ve harita kontrolü dosya commitlerinden sonra.
- 17.59 · Ek tur 2. URL 23707 → 4946, üç alan 13206 → 11444, tarih
  7695 → 4097. Desteklenmeyen desen ve döngü çıkışı ilk denemede
  P220/T002 verdi. Aralık koşulları ve döngü bayrağıyla http_test,
  sekiz pencere (8 sn), 100000 karşılaştırma ve 24 bozma geçti.
  Seçici test_tumu.
- 18.01 · Ek tur 3. Üç alan 11444 → 10950, URL 4946 → 4375, MIME
  4360 → 408 komut. Mikro 6 sn, taban eşliği 2,7 sn, http_test yeşil.
  Uzantı taramasını bir erken kesince dört harfli uzantı kabul edildi
  fakat noktasız ad da kabul edildi (39). Nokta sınırını ayrıca bozunca
  38. Toplam 31 derlenmiş bozma 5,6 sn, beklentilerle aynı.
  Seçici test_tumu.

## Kapanış

18.10 TSİ. [Bulgular ve yöntem](../../docs/drivers/codex249_bulgular.md).
İlk ve son üçer koşunun toplam komut ortancaları sayfa 407679 → 353840,
dosya 10560534 → 10273360, ardışık 192911 → 165617, istemci 60095 →
41832. Dosya farkı %2,72, kazanç sayılmadı. Kullanıcı memcpy sayısı
sırasıyla 64, 866, 63,25 ve 17 oldu. Değerler istek başına.

| Kapı | Çıkış | Duvar süresi (sn) |
|---|---:|---:|
| calistir_http249, boş iki önbellek | 0 | 51 |
| calistir_http249, hazır çekirdek | 0 | 24 |
| olc249.py, üçüncü ölçüm | 0 | 11 |
| calistir_ag236 | 0 | 20 |
| calistir_arm_http111 | 0 | 29 |
| calistir_kem_os_arm_ag | 0 | 282 |
| calistir_chatgpt_kopru | 0 | 50 |
| calistir_kapi_kayit | 0 | 2 |
| calistir_kapi178 | 0 | 2 |
| calistir_kapi_kapsam | 0 | 1 |
| calistir_belge_baglari | 0 | 2 |
| calistir_tarif_tasinabilir | 0 | <1 |
| calistir_sabotaj158 | 0 | 2 |
| uretilenler_yenile | 0 | 6 |
| calistir_uretilenler | 0 | 4 |
| lint | 0 | 9 |
| calistir_kapi_secici | 0 | 11 |

HTTP249 iç süresi 50,55 ve 23,56 sn. AG236 19,84 sn. ARM64 HTTP
152 bağlantı, 2216 kesit, sıfır yineleme. ARM ağında DHCP, ARP, ping,
TCP 1 MiB, HTTP 1048459 bayt ve Dalga 56'nın 123 örneği geçti. ARM
günlüklerinde kapı başına sekiz atlama metni var. Dördü RAM en çok
1 GiB iken üst bellek deneyi, dördü açılışın 34. örneğinin iç sayacı.
Hiçbir kapanış kapısı atlanmadı. Köprü kart ve 323 testi geçti.

Sürücü alt yapımı gereken HTTP249, AG236, kapi178 ve lint için
`make -j1 -f Makefile -f tests/drivers/Makefile.drivers` kullanıldı.
Diğerleri kök yapımında çalıştı. Harita satırları dosyalar commit
edildikten sonra doğrulandı. 1242 canlı satır, 1052 farklı kapı, 631
çağrı kalıbı. Son seçim 215 hedef. Paralel ek gereği test_secili
topluca çalıştırılmadı. Entegrasyon takımı Claude'a bırakıldı.

`python3 -B -X utf8 tools/sabotaj/denetle.py --yaz` 1,63 sn, rc=0.
1106 kayıt, 377 statik olarak çözülemeyen aday, sıfır hata. Yeni üç
aday konak tamponu uyarlaması, tek taraflı kapanış bozması ve TCG
sayacıdır. Üçü de değiştirilmeden önce beklenen eşleşme sayısını
denetler. Çalışmada 100000 eş yanıt, 4307 farklı bozuk yanıt ve dört
ölçüm penceresi görüldü. Geniş takım kaydı olmadığından envanter
yaşı bilinmiyor. Belge envanteri yalnız kök ve belgeler altını kapsar,
bu dalga o dizinlere yeni belge eklemedi. Yüzey haritası 473 → 474,
65 türev güncel. Lint uyarısız. Derleyici kusuru gözlenmedi.
